from celery import shared_task
from django.core.management import call_command
from django.utils import timezone
import io

@shared_task(bind=True, retry_backoff=True, max_retries=3)
def calculate_daily_analytics_task(self):
    """
    Celery task to run the daily analytics management command.
    """
    try:
                                                                    
        with io.StringIO() as stdout_buffer, io.StringIO() as stderr_buffer:
            call_command('calculate_daily_analytics', stdout=stdout_buffer, stderr=stderr_buffer)
            self.request.logger.info(f"Daily analytics command output: {stdout_buffer.getvalue()}")
            if stderr_buffer.getvalue():
                self.request.logger.error(f"Daily analytics command error: {stderr_buffer.getvalue()}")
        return {'status': 'success'}
    except Exception as e:
        self.request.logger.error(f"Error calculating daily analytics: {e}")
        raise self.retry(exc=e, countdown=60 * 5)                        

@shared_task(bind=True, retry_backoff=True, max_retries=5)
def generate_organization_report_csv(self, organization_id, user_email, start_date_str=None, end_date_str=None):
    """
    Generates a comprehensive report for an organization and emails it.
    """
    from organizations.models import Organization
    from tasks.models import Task
    from comments.models import Comment
    from billing.models import DailyAnalytics
    import csv
    from io import StringIO
    from datetime import datetime
    from django.core.mail import EmailMessage
    from django.conf import settings

    try:
        organization = Organization.objects.get(id=organization_id)
        report_title = f"Organization Report: {organization.name}"

        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date() if start_date_str else None
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date() if end_date_str else None

                                                             
        tasks = Task.objects.filter(organization=organization)
        comments = Comment.objects.filter(organization=organization)
        analytics = DailyAnalytics.objects.filter(organization=organization)

        if start_date:
            tasks = tasks.filter(created_at__date__gte=start_date)
            comments = comments.filter(created_at__date__gte=start_date)
            analytics = analytics.filter(date__gte=start_date)
        if end_date:
            tasks = tasks.filter(created_at__date__lte=end_date)
            comments = comments.filter(created_at__date__lte=end_date)
            analytics = analytics.filter(date__lte=end_date)


        csv_buffer = StringIO()
        writer = csv.writer(csv_buffer)

        writer.writerow([report_title])
        writer.writerow(['Date Range:', f"{start_date or 'All Time'} to {end_date or 'All Time'}"])
        writer.writerow([])

                         
        writer.writerow(['Metric', 'Value'])
        writer.writerow(['Total Projects', organization.projects.count()])
        writer.writerow(['Total Tasks', tasks.count()])
        writer.writerow(['Open Tasks', tasks.filter(status__in=['Open', 'In Progress', 'Review']).count()])
        writer.writerow(['Closed Tasks', tasks.filter(status='Closed').count()])
        writer.writerow(['Total Comments', comments.count()])
        writer.writerow(['Total Storage (GB)', f"{organization.billing.current_storage_bytes / (1024**3) :.2f}"])
        writer.writerow([])

                         
        writer.writerow(['Daily Analytics'])
        writer.writerow(['Date', 'Total Projects', 'Total Tasks', 'Open Tasks', 'Closed Tasks', 'New Tasks', 'New Comments', 'Storage Used (GB)'])
        for entry in analytics.order_by('date'):
            writer.writerow([
                entry.date.strftime('%Y-%m-%d'),
                entry.total_projects,
                entry.total_tasks,
                entry.open_tasks,
                entry.closed_tasks,
                entry.new_tasks_today,
                entry.new_comments_today,
                f"{entry.storage_used_bytes / (1024**3) :.2f}"
            ])
        writer.writerow([])

                                                         
                                           
                                                                                                  
                                                                     
                               
                             
                                    
                              
                                                                        
                                                                                 
                                                               
                

        csv_file_content = csv_buffer.getvalue()
        file_name = f"{organization.slug}_report_{timezone.now().strftime('%Y%m%d%H%M%S')}.csv"

        email = EmailMessage(
            subject=f"Analytics Report for {organization.name}",
            body=f"Please find attached the comprehensive analytics report for your organization '{organization.name}'.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[user_email]
        )
        email.attach(file_name, csv_file_content, 'text/csv')
        email.send()

        self.request.logger.info(f"CSV report for organization {organization.name} sent to {user_email}")
        return {'status': 'success', 'message': 'Report sent successfully.'}

    except Organization.DoesNotExist:
        self.request.logger.error(f"Organization with ID {organization_id} not found for report generation.")
        raise self.retry(countdown=60 * 5)
    except Exception as e:
        self.request.logger.error(f"Error generating organization report for {organization_id}: {e}", exc_info=True)
        raise self.retry(exc=e, countdown=60)