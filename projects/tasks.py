from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils import timezone
from .models import Project
from tasks.models import Task
from organizations.models import OrganizationMembership

@shared_task(bind=True, retry_backoff=True, max_retries=5)
def send_daily_project_digest(self):
    """
    Sends a daily digest email to project members for tasks that are open or due soon.
    """
    today = timezone.localdate()
    tomorrow = today + timedelta(days=1)

    organizations = OrganizationMembership.objects.values_list('organization_id', flat=True).distinct()

    for org_id in organizations:
        projects_in_org = Project.objects.filter(organization_id=org_id, status='Active')
        for project in projects_in_org:
            tasks_today = Task.objects.filter(
                project=project,
                due_date=today,
                status__in=['Open', 'In Progress']
            )
            tasks_tomorrow = Task.objects.filter(
                project=project,
                due_date=tomorrow,
                status__in=['Open', 'In Progress']
            )
            open_tasks = Task.objects.filter(
                project=project,
                status__in=['Open', 'In Progress']
            ).exclude(due_date__lte=today)                                           

            if not tasks_today.exists() and not tasks_tomorrow.exists() and not open_tasks.exists():
                continue

                                                                           
            members_to_notify = OrganizationMembership.objects.filter(
                organization=project.organization
            ).select_related('user')

            for member_ship in members_to_notify:
                user = member_ship.user
                mail_subject = f"Daily Project Digest for {project.name}"
                message = render_to_string('projects/emails/daily_digest.html', {
                    'user': user,
                    'project': project,
                    'tasks_today': tasks_today,
                    'tasks_tomorrow': tasks_tomorrow,
                    'open_tasks': open_tasks,
                    'domain': settings.SITE_URL if hasattr(settings, 'SITE_URL') else 'yourdomain.com',                              
                })
                try:
                    send_mail(mail_subject, message, settings.DEFAULT_FROM_EMAIL, [user.email])
                    print(f"Sent digest for project {project.name} to {user.email}")
                except Exception as e:
                    print(f"Failed to send digest to {user.email}: {e}")
                    self.retry(exc=e, countdown=60)                         

@shared_task(bind=True, retry_backoff=True, max_retries=5)
def export_project_tasks_csv(self, project_id, user_email):
    """
    Exports all tasks for a project to a CSV file and emails it to the user.
    Uses 'bind=True' for self.request.
    """
    from projects.models import Project
    from tasks.models import Task
    import csv
    from io import StringIO

    try:
        project = Project.objects.get(id=project_id)
        tasks = Task.objects.filter(project=project).order_by('created_at')

                              
        csv_buffer = StringIO()
        writer = csv.writer(csv_buffer)

                      
        writer.writerow(['Title', 'Description', 'Status', 'Priority', 'Assigned To', 'Due Date', 'Created At'])

                         
        for task in tasks:
            assigned_to_email = task.assigned_to.email if task.assigned_to else 'N/A'
            writer.writerow([
                task.title,
                task.description,
                task.status,
                task.priority,
                assigned_to_email,
                task.due_date.strftime('%Y-%m-%d') if task.due_date else 'N/A',
                task.created_at.strftime('%Y-%m-%d %H:%M:%S')
            ])

        csv_file_content = csv_buffer.getvalue()
        file_name = f"tasks_for_{project.name}_{timezone.now().strftime('%Y%m%d%H%M%S')}.csv"

        from django.core.mail import EmailMessage
        email = EmailMessage(
            subject=f"Project Task Export: {project.name}",
            body=f"Please find attached the CSV export of tasks for your project '{project.name}'.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[user_email]
        )
        email.attach(file_name, csv_file_content, 'text/csv')
        email.send()

        print(f"CSV export for project {project.name} sent to {user_email}")
        return {'status': 'success', 'message': 'CSV export sent successfully.'}

    except Project.DoesNotExist:
        print(f"Project with ID {project_id} not found for CSV export.")
        raise self.retry(countdown=5 * 60)                                          
    except Exception as e:
        print(f"Error exporting CSV for project {project_id}: {e}")
        raise self.retry(exc=e, countdown=60)                         