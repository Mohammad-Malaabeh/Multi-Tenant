from django.shortcuts import render, redirect
from django.conf import settings
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from djstripe.models import Price, Customer, Subscription
from organizations.mixins import OrganizationRequiredMixin
from django.views.generic import View
from billing.models import Plan, OrganizationBilling

from billing.serializers import (
    PlanSerializer, OrganizationBillingSerializer,
    CheckoutSessionSerializer, CheckoutSessionResponseSerializer
)

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

import stripe

stripe.api_key = settings.STRIPE_SECRET_KEY

class BillingView(OrganizationRequiredMixin, View):
    template_name = 'billing/billing_dashboard.html'

    def get(self, request, *args, **kwargs):
        organization = request.organization
        organization_billing = organization.billing

                                         
        plans = Plan.objects.select_related('stripe_product').all()
        stripe_prices = Price.objects.filter(active=True).select_related('product')

                                                 
        plan_data = []
        for plan in plans:
            price_for_plan = stripe_prices.filter(product=plan.stripe_product).first()
            plan_data.append({
                'plan': plan,
                'price': price_for_plan
            })

        context = {
            'organization': organization,
            'organization_billing': organization_billing,
            'plans': plan_data,
            'stripe_public_key': settings.STRIPE_PUBLIC_KEY,
        }
        return render(request, self.template_name, context)


@login_required
def create_checkout_session(request, price_id):
    """
    Creates a Stripe Checkout Session for a new subscription.
    """
    if not request.organization:
        messages.error(request, "Please select an organization before subscribing.")
        return redirect('organizations:list')

    organization_billing = request.organization.billing
    organization_name = request.organization.name

    try:
                                     
        stripe_price = Price.objects.get(id=price_id)
    except Price.DoesNotExist:
        messages.error(request, "Selected plan not found.")
        return redirect('billing:dashboard')

                                          
    if not organization_billing.stripe_customer:
        customer = stripe.Customer.create(
            email=request.user.email,
            name=request.user.get_full_name() or request.user.email,
            metadata={'organization_id': str(request.organization.id), 'organization_name': organization_name},
        )
        organization_billing.stripe_customer = Customer.sync_from_stripe_data(customer)
        organization_billing.save()
    else:
        customer = organization_billing.stripe_customer.api_retrieve()

    try:
        checkout_session = stripe.checkout.Session.create(
            customer=customer.id,
            line_items=[
                {
                    'price': stripe_price.id,
                    'quantity': 1,
                },
            ],
            mode='subscription',
            success_url=request.build_absolute_uri(reverse('billing:success')),
            cancel_url=request.build_absolute_uri(reverse('billing:dashboard')),
            metadata={
                'organization_id': str(request.organization.id),
                'user_id': str(request.user.id),
            },
        )
        return redirect(checkout_session.url, code=303)
    except Exception as e:
        messages.error(request, f"Stripe checkout error: {e}")
        return redirect('billing:dashboard')

@login_required
def customer_portal(request):
    """
    Redirects to Stripe Customer Portal for managing subscriptions.
    """
    if not request.organization or not request.organization.billing.stripe_customer:
        messages.error(request, "Your organization does not have a Stripe customer record.")
        return redirect('billing:dashboard')

    customer_id = request.organization.billing.stripe_customer.id

    try:
        portal_session = stripe.billing_portal.Session.create(
            customer=customer_id,
            return_url=request.build_absolute_uri(reverse('billing:dashboard')),
        )
        return redirect(portal_session.url)
    except Exception as e:
        messages.error(request, f"Stripe customer portal error: {e}")
        return redirect('billing:dashboard')

@login_required
def subscription_success(request):
    messages.success(request, "Subscription process completed successfully! Your plan will be updated shortly.")
    return redirect('billing:dashboard')


                             

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_available_plans(request):
    """
    API endpoint to get all available plans with pricing information.
    Returns plans with both monthly and annual pricing.
    """
    plans = Plan.objects.select_related('stripe_product').all()
    serializer = PlanSerializer(plans, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_current_billing(request):
    """
    API endpoint to get current organization billing information.
    """
    if not hasattr(request, 'organization') or not request.organization:
        return Response(
            {'error': 'No organization selected'},
            status=status.HTTP_400_BAD_REQUEST
        )

    organization_billing = request.organization.billing
    serializer = OrganizationBillingSerializer(organization_billing)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_checkout_session_api(request):
    """
    API endpoint to create a Stripe Checkout Session.
    Expects: price_id, plan_id, billing_interval (month/year)
    Returns: session_url and session_id
    """
    if not hasattr(request, 'organization') or not request.organization:
        return Response(
            {'error': 'Please select an organization before subscribing.'},
            status=status.HTTP_400_BAD_REQUEST
        )

                           
    serializer = CheckoutSessionSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    price_id = serializer.validated_data['price_id']
    plan_id = serializer.validated_data['plan_id']
    billing_interval = serializer.validated_data['billing_interval']

                                                                                           
    billings_qs = OrganizationBilling.objects.filter(
        organization=request.organization
    ).order_by("id")

    if billings_qs.exists():
                                                          
        organization_billing = billings_qs.first()
        for duplicate in billings_qs[1:]:
            duplicate.delete()
    else:
        organization_billing = OrganizationBilling.objects.create(
            organization=request.organization
        )

    organization_name = request.organization.name

    try:
                                                                 
        stripe_price = Price.objects.get(id=price_id)
    except Price.DoesNotExist:
        return Response(
            {'error': f'Selected price not found: {price_id}'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': f'Error fetching price: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

                            
    try:
        plan = Plan.objects.get(id=plan_id)
    except Plan.DoesNotExist:
        return Response(
            {'error': 'Plan not found.'},
            status=status.HTTP_404_NOT_FOUND
        )

                                          
    if not organization_billing.stripe_customer:
        try:
            customer = stripe.Customer.create(
                email=request.user.email,
                name=request.user.get_full_name() or request.user.email,
                metadata={
                    'organization_id': str(request.organization.id),
                    'organization_name': organization_name
                },
            )
            organization_billing.stripe_customer = Customer.sync_from_stripe_data(customer)
            organization_billing.save()
        except Exception as e:
            return Response(
                {'error': f'Failed to create Stripe customer: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    else:
        try:
            customer = organization_billing.stripe_customer.api_retrieve()
        except Exception as e:
            return Response(
                {'error': f'Failed to retrieve Stripe customer: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    try:
        checkout_session = stripe.checkout.Session.create(
            customer=customer.id,
            line_items=[
                {
                    'price': stripe_price.id,
                    'quantity': 1,
                },
            ],
            mode='subscription',
                                                                  
                                                                                       
            success_url="http://localhost:4200/billing?session_id={CHECKOUT_SESSION_ID}",
            cancel_url="http://localhost:4200/billing",
            metadata={
                'organization_id': str(request.organization.id),
                'user_id': str(request.user.id),
                'plan_id': str(plan_id),
                'billing_interval': billing_interval,
            },
        )

        response_serializer = CheckoutSessionResponseSerializer({
            'session_url': checkout_session.url,
            'session_id': checkout_session.id
        })

        return Response(response_serializer.data, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response(
                    'quantity': 1,
                },
            ],
            mode='subscription',
            success_url=request.build_absolute_uri(reverse('billing:success')),
            cancel_url=request.build_absolute_uri(reverse('billing:dashboard')),
            metadata={
                'organization_id': str(request.organization.id),
                'user_id': str(request.user.id),
            },
        )
        return redirect(checkout_session.url, code=303)
    except Exception as e:
        messages.error(request, f"Stripe checkout error: {e}")
        return redirect('billing:dashboard')

@login_required
def customer_portal(request):
    """
    Redirects to Stripe Customer Portal for managing subscriptions.
    """
    if not request.organization or not request.organization.billing.stripe_customer:
        messages.error(request, "Your organization does not have a Stripe customer record.")
        return redirect('billing:dashboard')

    customer_id = request.organization.billing.stripe_customer.id

    try:
        portal_session = stripe.billing_portal.Session.create(
            customer=customer_id,
            return_url=request.build_absolute_uri(reverse('billing:dashboard')),
        )
        return redirect(portal_session.url)
    except Exception as e:
        messages.error(request, f"Stripe customer portal error: {e}")
        return redirect('billing:dashboard')

@login_required
def subscription_success(request):
    messages.success(request, "Subscription process completed successfully! Your plan will be updated shortly.")
    return redirect('billing:dashboard')


                             

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_available_plans(request):
    """
    API endpoint to get all available plans with pricing information.
    Returns plans with both monthly and annual pricing.
    """
    plans = Plan.objects.select_related('stripe_product').all()
    serializer = PlanSerializer(plans, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_current_billing(request):
    """
    API endpoint to get current organization billing information.
    """
    if not hasattr(request, 'organization') or not request.organization:
        return Response(
            {'error': 'No organization selected'},
            status=status.HTTP_400_BAD_REQUEST
        )

    organization_billing = request.organization.billing
    serializer = OrganizationBillingSerializer(organization_billing)
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_checkout_session_api(request):
    """
    API endpoint to create a Stripe Checkout Session.
    Expects: price_id, plan_id, billing_interval (month/year)
    Returns: session_url and session_id
    """
    if not hasattr(request, 'organization') or not request.organization:
        return Response(
            {'error': 'Please select an organization before subscribing.'},
            status=status.HTTP_400_BAD_REQUEST
        )

                           
    serializer = CheckoutSessionSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    price_id = serializer.validated_data['price_id']
    plan_id = serializer.validated_data['plan_id']
    billing_interval = serializer.validated_data['billing_interval']

                                                                                           
    billings_qs = OrganizationBilling.objects.filter(
        organization=request.organization
    ).order_by("id")

    if billings_qs.exists():
                                                          
        organization_billing = billings_qs.first()
        for duplicate in billings_qs[1:]:
            duplicate.delete()
    else:
        organization_billing = OrganizationBilling.objects.create(
            organization=request.organization
        )

    organization_name = request.organization.name

    try:
                                                                 
        stripe_price = Price.objects.get(id=price_id)
    except Price.DoesNotExist:
        return Response(
            {'error': f'Selected price not found: {price_id}'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return Response(
            {'error': f'Error fetching price: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

                            
    try:
        plan = Plan.objects.get(id=plan_id)
    except Plan.DoesNotExist:
        return Response(
            {'error': 'Plan not found.'},
            status=status.HTTP_404_NOT_FOUND
        )

                                          
    if not organization_billing.stripe_customer:
        try:
            customer = stripe.Customer.create(
                email=request.user.email,
                name=request.user.get_full_name() or request.user.email,
                metadata={
                    'organization_id': str(request.organization.id),
                    'organization_name': organization_name
                },
            )
            organization_billing.stripe_customer = Customer.sync_from_stripe_data(customer)
            organization_billing.save()
        except Exception as e:
            return Response(
                {'error': f'Failed to create Stripe customer: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    else:
        try:
            customer = organization_billing.stripe_customer.api_retrieve()
        except Exception as e:
            return Response(
                {'error': f'Failed to retrieve Stripe customer: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    try:
        checkout_session = stripe.checkout.Session.create(
            customer=customer.id,
            line_items=[
                {
                    'price': stripe_price.id,
                    'quantity': 1,
                },
            ],
            mode='subscription',
                                                                  
                                                                                       
            success_url="http://localhost:4200/billing?session_id={CHECKOUT_SESSION_ID}",
            cancel_url="http://localhost:4200/billing",
            metadata={
                'organization_id': str(request.organization.id),
                'user_id': str(request.user.id),
                'plan_id': str(plan_id),
                'billing_interval': billing_interval,
            },
        )

        response_serializer = CheckoutSessionResponseSerializer({
            'session_url': checkout_session.url,
            'session_id': checkout_session.id
        })

        return Response(response_serializer.data, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response(
            {'error': f'Stripe checkout error: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_checkout_session(request):
    """
    API endpoint to verify a checkout session and sync the subscription immediately.
    Expects: session_id
    """
    session_id = request.data.get('session_id')
    if not session_id:
        return Response({'error': 'Session ID is required'}, status=status.HTTP_400_BAD_REQUEST)

    try:
                                          
        session = stripe.checkout.Session.retrieve(session_id)
        
        print(f"[VERIFY] Session mode: {session.mode}, subscription: {session.subscription}")
        
        if session.mode != 'subscription':
             return Response({'error': 'Not a subscription session'}, status=status.HTTP_400_BAD_REQUEST)

                                                            
        if session.subscription:
                                                       
            stripe_sub = stripe.Subscription.retrieve(session.subscription)
            print(f"[VERIFY] Stripe subscription status: {stripe_sub.status}")
            
                                                        
            product_id = None
            if stripe_sub.get('items') and stripe_sub['items'].get('data'):
                first_item = stripe_sub['items']['data'][0]
                if first_item.get('price') and first_item['price'].get('product'):
                    product_id = first_item['price']['product']
                    print(f"[VERIFY] Product ID from subscription: {product_id}")
            
                                   
            sub = Subscription.sync_from_stripe_data(stripe_sub)
            print(f"[VERIFY] Synced subscription ID: {sub.id}, status: {sub.status}")
            
                                            
            if session.customer:
                Customer.sync_from_stripe_data(stripe.Customer.retrieve(session.customer))
                print(f"[VERIFY] Synced customer: {session.customer}")
            
                                                                                           
            if product_id and request.organization:
                try:
                    from djstripe.models import Product
                    stripe_product = Product.objects.get(id=product_id)
                    plan = Plan.objects.get(stripe_product=stripe_product)
                    
                                                     
                    org_billing = request.organization.billing
                    org_billing.current_subscription = sub
                    org_billing.current_plan = plan
                    org_billing.save()
                    
                    print(f"[VERIFY] ✓ Updated {request.organization.name} to {plan.name}")
                except (Product.DoesNotExist, Plan.DoesNotExist) as e:
                    print(f"[VERIFY] WARNING: Could not update plan: {e}")

            return Response({'status': 'success', 'subscription_id': sub.id}, status=status.HTTP_200_OK)
            
        return Response({'status': 'pending', 'message': 'Subscription not yet created'}, status=status.HTTP_200_OK)

    except Exception as e:
        print(f"[VERIFY ERROR] {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return Response(
            {'error': f'Verification failed: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )