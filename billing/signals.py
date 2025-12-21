                    
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from organizations.models import Organization
from djstripe.models import Customer, Subscription
from .models import OrganizationBilling, Plan              
from comments.models import Attachment                                          

@receiver(post_save, sender=Organization)
def create_organization_billing(sender, instance, created, **kwargs):
    if created:
        default_plan = Plan.objects.filter(is_default=True).first()
        if not default_plan:
            print("WARNING: No default billing plan found! Please create one in admin and mark it as default.")

        OrganizationBilling.objects.create(
            organization=instance,
            current_plan=default_plan
        )

@receiver(post_save, sender=Customer)
def sync_stripe_customer_to_organization_billing(sender, instance, created, **kwargs):
    if created:
        try:
            billings = OrganizationBilling.objects.filter(
                organization__owner__email=instance.email
            ).order_by('id')

            if not billings.exists():
                raise OrganizationBilling.DoesNotExist()

            organization_billing = billings.first()

                                                                        
            for duplicate in billings[1:]:
                duplicate.delete()

            organization_billing.stripe_customer = instance
            organization_billing.save()
        except OrganizationBilling.DoesNotExist:
            print(f"No OrganizationBilling found for customer {instance.email}. Will link later or manually.")

@receiver(post_save, sender=Subscription)
def sync_stripe_subscription_to_organization_billing(sender, instance, created, **kwargs):
    if instance.customer and instance.customer.email:
        try:
            billings = OrganizationBilling.objects.filter(
                stripe_customer=instance.customer
            ).order_by('id')

            if not billings.exists():
                raise OrganizationBilling.DoesNotExist()

            org_billing = billings.first()

                                                                        
            for duplicate in billings[1:]:
                duplicate.delete()
            org_billing.current_subscription = instance

                                                                                                       
                                                                           
            subscription_item = instance.items.first()
            
            if subscription_item and subscription_item.price and subscription_item.price.product:
                try:
                    plan = Plan.objects.get(stripe_product=subscription_item.price.product)
                    org_billing.current_plan = plan
                except Plan.DoesNotExist:
                    print(f"WARNING: No matching Plan found for Stripe Product {subscription_item.price.product.name}. Check your billing setup.")
            else:
                                                                                
                print(f"WARNING: No subscription items or product found for Subscription {instance.id}")
                                                                                            
                                   
                pass

            org_billing.save()
            print(f"Organization {org_billing.organization.name} subscription updated to {instance.status}.")

        except OrganizationBilling.DoesNotExist:
            print(f"No OrganizationBilling found for Stripe Customer {instance.customer.email}. Unable to link subscription.")

                                                 
@receiver(post_save, sender=Attachment)
def update_organization_storage_on_attachment_save(sender, instance, created, **kwargs):
    if instance.organization:
                                                                       
        if hasattr(instance.organization, 'billing'):
            instance.organization.billing.update_storage_usage()
            print(f"Storage updated for org {instance.organization.name} after attachment save.")


@receiver(post_delete, sender=Attachment)
def update_organization_storage_on_attachment_delete(sender, instance, **kwargs):
    if instance.organization:
        if hasattr(instance.organization, 'billing'):
            instance.organization.billing.update_storage_usage()
            print(f"Storage updated for org {instance.organization.name} after attachment delete.")