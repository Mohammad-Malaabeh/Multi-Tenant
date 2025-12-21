"""
Management command to export organization data to CSV.
Usage: python manage.py export_org_data <org_id_or_slug> [--output=path/to/file.csv]
"""
import csv
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone
from organizations.models import Organization
from projects.models import Project
from tasks.models import Task


class Command(BaseCommand):
    help = 'Export organization data to CSV'

    def add_arguments(self, parser):
        parser.add_argument('org_id', type=str, help='Organization ID or slug')
        parser.add_argument(
            '--output',
            type=str,
            default=None,
            help='Output file path (default: org_<slug>_<timestamp>.csv)'
        )

    def handle(self, *args, **options):
        org_id = options['org_id']
        
                                               
        try:
            try:
                organization = Organization.objects.get(id=org_id)
            except ValueError:
                organization = Organization.objects.get(slug=org_id)
        except Organization.DoesNotExist:
            raise CommandError(f'Organization "{org_id}" does not exist')

                                  
        output_file = options['output']
        if not output_file:
            timestamp = timezone.now().strftime('%Y%m%d_%H%M%S')
            output_file = f'org_{organization.slug}_{timestamp}.csv'

                     
        self.stdout.write(f'Exporting data for organization: {organization.name}')
        
        projects = Project.objects.filter(organization=organization).prefetch_related('tasks')
        
        with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
                          
            writer.writerow([
                'Project ID', 'Project Name', 'Project Created',
                'Task ID', 'Task Title', 'Task Status', 'Task Created', 'Task Completed'
            ])
            
                        
            for project in projects:
                for task in project.tasks.all():
                    writer.writerow([
                        str(project.id),
                        project.name,
                        project.created_at.isoformat(),
                        str(task.id),
                        task.title,
                        task.status,
                        task.created_at.isoformat(),
                        task.completed_at.isoformat() if task.completed_at else ''
                    ])
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully exported data to {output_file}')
        )
