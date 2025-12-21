"""
Management command to cleanup duplicate OrganizationBilling records.
Usage: python manage.py cleanup_duplicate_billing [--dry-run]
"""
from django.core.management.base import BaseCommand
from django.db.models import Count
from billing.models import OrganizationBilling


class Command(BaseCommand):
    help = 'Cleanup duplicate OrganizationBilling records, keeping the oldest'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be deleted without actually deleting',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
                                                          
        duplicates = OrganizationBilling.objects.values('organization').annotate(
            count=Count('id')
        ).filter(count__gt=1)
        
        if not duplicates:
            self.stdout.write(self.style.SUCCESS('No duplicate billing records found'))
            return
        
        total_deleted = 0
        
        for dup in duplicates:
            org_id = dup['organization']
            count = dup['count']
            
                                                                       
            billings = OrganizationBilling.objects.filter(
                organization_id=org_id
            ).order_by('id')
            
                                                          
            to_delete = billings[1:]
            
            self.stdout.write(
                f'Organization {org_id}: Keeping billing ID {billings.first().id}, '
                f'deleting {count-1} duplicates'
            )
            
            if not dry_run:
                deleted_count = len(to_delete)
                for billing in to_delete:
                    billing.delete()
                total_deleted += deleted_count
                self.stdout.write(self.style.WARNING(f'  Deleted {deleted_count} records'))
            else:
                self.stdout.write(self.style.WARNING(f'  Would delete {count-1} records'))
        
        if dry_run:
            self.stdout.write(
                self.style.WARNING(f'\nDRY RUN: No records were actually deleted')
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(f'\nSuccessfully deleted {total_deleted} duplicate billing records')
            )
