from django.core.management.base import BaseCommand
from billing.models import Plan, OrganizationBilling
from organizations.models import Organization
from djstripe.models import Product


class Command(BaseCommand):
    help = 'Create default billing plans and assign them to organizations'

    def handle(self, *args, **options):
                                              
        FREE_PRODUCT_ID = "prod_TV97P5nZy5DoYh"

                                           
        free_stripe_product = Product.objects.filter(id=FREE_PRODUCT_ID).first()

                                                              
        free_plan, created = Plan.objects.get_or_create(
            slug='free',
            defaults={
                'name': 'Free Plan',
                'description': 'Basic features for small teams',
                'max_projects': 5,
                'max_members': 5,
                'storage_gb': 1,
                'is_default': True,
                'stripe_product': free_stripe_product,
            }
        )
        
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created Free Plan with 1 GB storage'))
        else:
                                           
            if not free_plan.is_default:
                free_plan.is_default = True
                free_plan.save()
                self.stdout.write(self.style.SUCCESS(f'Marked Free Plan as default'))
            
                                      
            if free_plan.storage_gb == 0:
                free_plan.storage_gb = 1
                free_plan.save()
                self.stdout.write(self.style.SUCCESS(f'Updated Free Plan storage to 1 GB'))
            else:
                self.stdout.write(self.style.WARNING(f'Free Plan already exists with {free_plan.storage_gb} GB storage'))

                                                                  
        if free_stripe_product and free_plan.stripe_product != free_stripe_product:
            free_plan.stripe_product = free_stripe_product
            free_plan.save(update_fields=["stripe_product"])
            self.stdout.write(self.style.SUCCESS("Linked Free Plan to Stripe Product prod_TV97P5nZy5DoYh"))

                                                
        deleted_plans = Plan.objects.exclude(slug='free').delete()
        if deleted_plans[0] > 0:
            self.stdout.write(self.style.WARNING(f'Deleted {deleted_plans[0]} test/non-free plans'))
        else:
            self.stdout.write(self.style.SUCCESS('No test plans to delete'))

                                                                  
        for org in Organization.objects.all():
            billing, created = OrganizationBilling.objects.get_or_create(
                organization=org,
                defaults={'current_plan': free_plan}
            )
            
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created billing for {org.name} with Free Plan'))
            elif billing.current_plan is None:
                billing.current_plan = free_plan
                billing.save()
                self.stdout.write(self.style.SUCCESS(f'Assigned Free Plan to {org.name}'))
            else:
                self.stdout.write(self.style.WARNING(f'{org.name} already has {billing.current_plan.name}'))

                             
        self.stdout.write('\n' + self.style.SUCCESS('Current Plans Summary:'))
        for plan in Plan.objects.all():
            org_count = OrganizationBilling.objects.filter(current_plan=plan).count()
            self.stdout.write(f'  - {plan.name}: {plan.storage_gb} GB storage, {org_count} organization(s)')
        
        total_orgs = Organization.objects.count()
        orgs_with_billing = OrganizationBilling.objects.count()
        self.stdout.write(f'\nTotal organizations: {total_orgs}, with billing setup: {orgs_with_billing}')
