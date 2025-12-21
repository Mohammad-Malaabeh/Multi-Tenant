from django.core.management.base import BaseCommand
from billing.models import Plan, OrganizationBilling
from organizations.models import Organization
from djstripe.models import Product


class Command(BaseCommand):
    help = 'Create all billing plans (Free, Pro, Enterprise) with Stripe products'

    def handle(self, *args, **options):
        # Stripe Product IDs (update these with your actual Stripe product IDs)
        STRIPE_PRODUCTS = {
            'free': 'prod_TV97P5nZy5DoYh',  # Free Plan Product ID
            'pro': 'prod_TV9m1LmsSd9fnR',   # Pro Plan Product ID  
            'enterprise': 'prod_TUkLcp7M8UjA9h'  # Enterprise Plan Product ID
        }

        # Plan configurations
        PLAN_CONFIGS = {
            'free': {
                'name': 'Free Plan',
                'slug': 'free',
                'description': 'Basic features for small teams',
                'max_projects': 5,
                'max_members': 5,
                'storage_gb': 1,
                'is_default': True,
                'monthly_price_usd': 0,
                'annual_price_usd': 0,
            },
            'pro': {
                'name': 'Pro Plan',
                'slug': 'pro',
                'description': 'Advanced features for growing teams',
                'max_projects': 20,
                'max_members': 20,
                'storage_gb': 10,
                'is_default': False,
                'monthly_price_usd': 29.99,
                'annual_price_usd': 299.99,
            },
            'enterprise': {
                'name': 'Enterprise Plan',
                'slug': 'enterprise',
                'description': 'Unlimited power for large organizations',
                'max_projects': 100,
                'max_members': 100,
                'storage_gb': 100,
                'is_default': False,
                'monthly_price_usd': 99.99,
                'annual_price_usd': 999.99,
            }
        }

        self.stdout.write(self.style.SUCCESS('Setting up all billing plans...'))

        for plan_key, config in PLAN_CONFIGS.items():
            # Get Stripe product
            stripe_product_id = STRIPE_PRODUCTS.get(plan_key)
            stripe_product = None
            
            if stripe_product_id:
                stripe_product = Product.objects.filter(id=stripe_product_id).first()
                if stripe_product:
                    self.stdout.write(f'  Found Stripe product: {stripe_product.name}')
                else:
                    self.stdout.write(self.style.WARNING(f'  Stripe product not found: {stripe_product_id}'))
            else:
                self.stdout.write(self.style.WARNING(f'  No Stripe product ID configured for {plan_key}'))

            # Create or update plan
            plan, created = Plan.objects.get_or_create(
                slug=config['slug'],
                defaults={
                    'name': config['name'],
                    'description': config['description'],
                    'max_projects': config['max_projects'],
                    'max_members': config['max_members'],
                    'storage_gb': config['storage_gb'],
                    'is_default': config['is_default'],
                    'stripe_product': stripe_product,
                    'monthly_price_usd': config['monthly_price_usd'],
                    'annual_price_usd': config['annual_price_usd'],
                }
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(f'  ✓ Created {config["name"]}'))
            else:
                # Update existing plan
                plan.name = config['name']
                plan.description = config['description']
                plan.max_projects = config['max_projects']
                plan.max_members = config['max_members']
                plan.storage_gb = config['storage_gb']
                plan.is_default = config['is_default']
                plan.stripe_product = stripe_product
                plan.monthly_price_usd = config['monthly_price_usd']
                plan.annual_price_usd = config['annual_price_usd']
                plan.save()
                self.stdout.write(self.style.SUCCESS(f'  ✓ Updated {config["name"]}'))

        # Setup billing for all organizations
        free_plan = Plan.objects.get(slug='free')
        
        for org in Organization.objects.all():
            billing, created = OrganizationBilling.objects.get_or_create(
                organization=org,
                defaults={'current_plan': free_plan}
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(f'  ✓ Created billing for {org.name}'))
            elif billing.current_plan is None:
                billing.current_plan = free_plan
                billing.save()
                self.stdout.write(self.style.SUCCESS(f'  ✓ Assigned Free Plan to {org.name}'))

        # Summary
        self.stdout.write('\n' + self.style.SUCCESS('=== Plans Summary ==='))
        for plan in Plan.objects.all().order_by('monthly_price_usd'):
            org_count = OrganizationBilling.objects.filter(current_plan=plan).count()
            price_info = f"${plan.monthly_price_usd}/mo" if plan.monthly_price_usd > 0 else "Free"
            self.stdout.write(f'  • {plan.name}: {price_info}, {plan.storage_gb} GB storage, {org_count} org(s)')
        
        total_orgs = Organization.objects.count()
        orgs_with_billing = OrganizationBilling.objects.count()
        self.stdout.write(f'\nTotal organizations: {total_orgs}, with billing setup: {orgs_with_billing}')
        
        self.stdout.write(self.style.SUCCESS('\n✅ All plans setup complete!'))
