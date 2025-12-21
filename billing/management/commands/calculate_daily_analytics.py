from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db.models import Count, Sum
from organizations.models import Organization
from projects.models import Project
from tasks.models import Task
from comments.models import Comment, Attachment
from billing.models import DailyAnalytics

class Command(BaseCommand):
    help = 'Calculates and stores daily analytics for all organizations.'

    def add_arguments(self, parser):
        parser.add_argument('--date', type=str, help='Date for which to calculate analytics (YYYY-MM-DD). Defaults to yesterday.')

    def handle(self, *args, **kwargs):
        input_date_str = kwargs['date']
        if input_date_str:
            target_date = timezone.datetime.strptime(input_date_str, '%Y-%m-%d').date()
        else:
            target_date = timezone.localdate() - timezone.timedelta(days=1)                       

        self.stdout.write(self.style.SUCCESS(f'Calculating daily analytics for {target_date}...'))

        organizations = Organization.objects.all()

        for org in organizations:
            self.stdout.write(f'Processing organization: {org.name}')

                            
            total_projects = Project.objects.filter(organization=org).count()

                         
            total_tasks = Task.objects.filter(organization=org).count()
            open_tasks = Task.objects.filter(organization=org, status__in=['Open', 'In Progress', 'Review']).count()
            closed_tasks = Task.objects.filter(organization=org, status='Closed').count()
            new_tasks_today = Task.objects.filter(organization=org, created_at__date=target_date).count()

                            
            new_comments_today = Comment.objects.filter(organization=org, created_at__date=target_date).count()

                           
            storage_used_bytes_agg = Attachment.objects.filter(organization=org).aggregate(Sum('file_size'))
            storage_used_bytes = storage_used_bytes_agg['file_size__sum'] or 0

                                                
            daily_analytics, created = DailyAnalytics.objects.update_or_create(
                organization=org,
                date=target_date,
                defaults={
                    'total_projects': total_projects,
                    'total_tasks': total_tasks,
                    'open_tasks': open_tasks,
                    'closed_tasks': closed_tasks,
                    'new_tasks_today': new_tasks_today,
                    'new_comments_today': new_comments_today,
                    'storage_used_bytes': storage_used_bytes,
                }
            )
            self.stdout.write(f'  - Analytics for {org.name} saved (Created: {created}).')

        self.stdout.write(self.style.SUCCESS('Daily analytics calculation complete.'))