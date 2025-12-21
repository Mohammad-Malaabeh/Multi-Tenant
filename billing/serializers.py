from rest_framework import serializers
from .models import Plan, OrganizationBilling
from djstripe.models import Price, Product


class PlanSerializer(serializers.ModelSerializer):
    """Serializer for Plan model with pricing information"""
    monthly_price = serializers.SerializerMethodField()
    annual_price = serializers.SerializerMethodField()
    monthly_price_id = serializers.SerializerMethodField()
    annual_price_id = serializers.SerializerMethodField()

    class Meta:
        model = Plan
        fields = [
            'id', 'name', 'slug', 'description',
            'max_projects', 'max_members', 'storage_gb',
            'is_default', 'monthly_price', 'annual_price',
            'monthly_price_id', 'annual_price_id'
        ]

    def get_monthly_price(self, obj):
        """Get monthly price for this plan"""
        try:
            if obj.stripe_product:
                                                                      
                prices = Price.objects.filter(
                    product=obj.stripe_product,
                    active=True
                ).all()
                
                for price in prices:
                    if price.recurring and price.recurring.get('interval') == 'month':
                        return {
                            'amount': price.unit_amount / 100,                      
                            'currency': price.currency.upper()
                        }
        except Exception as e:
            print(f"Error fetching monthly price for {obj.name}: {e}")
        return None

    def get_annual_price(self, obj):
        """Get annual price for this plan"""
        try:
            if obj.stripe_product:
                                                                      
                prices = Price.objects.filter(
                    product=obj.stripe_product,
                    active=True
                ).all()
                
                for price in prices:
                    if price.recurring and price.recurring.get('interval') == 'year':
                        return {
                            'amount': price.unit_amount / 100,                      
                            'currency': price.currency.upper()
                        }
        except Exception as e:
            print(f"Error fetching annual price for {obj.name}: {e}")
        return None

    def get_monthly_price_id(self, obj):
        """Get Stripe price ID for monthly billing"""
        try:
            if obj.stripe_product:
                                                                      
                prices = Price.objects.filter(
                    product=obj.stripe_product,
                    active=True
                ).all()
                
                for price in prices:
                    if price.recurring and price.recurring.get('interval') == 'month':
                        return price.id
        except Exception as e:
            print(f"Error fetching monthly price ID for {obj.name}: {e}")
        return None

    def get_annual_price_id(self, obj):
        """Get Stripe price ID for annual billing"""
        try:
            if obj.stripe_product:
                                                                      
                prices = Price.objects.filter(
                    product=obj.stripe_product,
                    active=True
                ).all()
                
                for price in prices:
                    if price.recurring and price.recurring.get('interval') == 'year':
                        return price.id
        except Exception as e:
            print(f"Error fetching annual price ID for {obj.name}: {e}")
        return None


class OrganizationBillingSerializer(serializers.ModelSerializer):
    """Serializer for OrganizationBilling model"""
    current_plan = PlanSerializer(read_only=True)
    has_active_subscription = serializers.BooleanField(read_only=True)
    storage_percentage_used = serializers.FloatField(read_only=True)
    max_projects = serializers.IntegerField(source='get_max_projects', read_only=True)
    max_members = serializers.IntegerField(source='get_max_members', read_only=True)
    max_storage_bytes = serializers.IntegerField(source='get_max_storage_bytes', read_only=True)

    class Meta:
        model = OrganizationBilling
        fields = [
            'organization', 'current_plan', 'current_storage_bytes',
            'has_active_subscription', 'storage_percentage_used',
            'max_projects', 'max_members', 'max_storage_bytes'
        ]


class CheckoutSessionSerializer(serializers.Serializer):
    """Serializer for checkout session creation request"""
    price_id = serializers.CharField(required=True, help_text="Stripe Price ID")
    plan_id = serializers.UUIDField(required=True, help_text="Internal Plan ID")
    billing_interval = serializers.ChoiceField(
        choices=['month', 'year'],
        required=True,
        help_text="Billing interval: month or year"
    )


class CheckoutSessionResponseSerializer(serializers.Serializer):
    """Serializer for checkout session response"""
    session_url = serializers.URLField(help_text="Stripe Checkout Session URL")
    session_id = serializers.CharField(help_text="Stripe Checkout Session ID")
