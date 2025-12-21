from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from django.utils.text import slugify
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags

from .models import Organization, OrganizationMembership, OrganizationJoinRequest
from realtime.models import Notification

def send_organization_membership_notification(membership, added_by=None):
    """
    Send email notification when a user is added to an organization.
    """
    try:
        from django.core.mail import send_mail
        from django.template.loader import render_to_string
        from django.utils.html import strip_tags
        
        subject = f"Welcome to {membership.organization.name}"
        template_name = "emails/organization_membership_notification.html"
        
        context = {
            "organization": membership.organization,
            "user": membership.user,
            "membership": membership,
            "added_by": added_by,
            "site_url": getattr(settings, 'SITE_URL', '127.0.0.1:8000'),
        }
        
        html_message = render_to_string(template_name, context)
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com'),
            recipient_list=[membership.user.email],
            html_message=html_message,
            fail_silently=True,
        )
    except Exception as e:
        print(f"Failed to send organization membership email: {e}")

@receiver(post_save, sender=OrganizationMembership)
def organization_membership_created(sender, instance, created, **kwargs):
    """
    Send email notification when a user is added to an organization.
    """
    if created:
        # Don't send email for default organization creation (owner case)
        # Only send for members added by others
        if instance.role != OrganizationMembership.MembershipRole.OWNER:
            send_organization_membership_notification(instance, added_by=instance.organization.owner)

@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_default_organization(sender, instance, created, **kwargs):
    if created and instance.is_active and not instance.is_superuser:                                            
        try:
                                                                 
            base_name = f"{instance.email.split('@')[0].replace('.', '')}'s Org"
            slug = slugify(base_name)
                                                                 
            original_slug = slug
            counter = 1
            while Organization.objects.filter(slug=slug).exists():
                slug = f"{original_slug}-{counter}"
                counter += 1

            organization = Organization.objects.create(
                name=f"{base_name}",
                slug=slug,
                owner=instance
            )
            OrganizationMembership.objects.create(
                organization=organization,
                user=instance,
                role=OrganizationMembership.MembershipRole.OWNER
            )
        except Exception as e:
                                                            
            print(f"Error creating default organization for {instance.email}: {e}")


def send_join_request_notification(join_request):
    """
    Send email notifications to organization owner and admins when someone requests to join.
    """
    try:
        # Get owner and admins
        admin_memberships = OrganizationMembership.objects.filter(
            organization=join_request.organization,
            role__in=[OrganizationMembership.MembershipRole.OWNER, OrganizationMembership.MembershipRole.ADMIN]
        )
        
        for membership in admin_memberships:
            subject = f"New Join Request: {join_request.user.email} wants to join {join_request.organization.name}"
            
            context = {
                "organization": join_request.organization,
                "requesting_user": join_request.user,
                "join_request": join_request,
                "site_url": getattr(settings, 'SITE_URL', '127.0.0.1:8000'),
            }
            
            # Create notification
            Notification.objects.create(
                user=membership.user,
                organization=join_request.organization,
                notification_type='org_join_request',
                title=f"New join request from {join_request.user.email}",
                message=f"{join_request.user.email} has requested to join {join_request.organization.name}",
                metadata={
                    'join_request_id': str(join_request.id),
                    'requesting_user_id': str(join_request.user.id),
                    'requesting_user_email': join_request.user.email,
                }
            )
            
            # Send email
            html_message = render_to_string("emails/organization_join_request.html", context)
            plain_message = strip_tags(html_message)
            
            send_mail(
                subject=subject,
                message=plain_message,
                from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com'),
                recipient_list=[membership.user.email],
                html_message=html_message,
                fail_silently=True,
            )
    except Exception as e:
        print(f"Failed to send join request notification: {e}")


def send_join_decision_notification(join_request):
    """
    Send email notification to the requesting user when their join request is approved/rejected.
    """
    try:
        subject = f"Join Request {'Approved' if join_request.status == 'APPROVED' else 'Rejected'}: {join_request.organization.name}"
        
        context = {
            "organization": join_request.organization,
            "user": join_request.user,
            "join_request": join_request,
            "site_url": getattr(settings, 'SITE_URL', '127.0.0.1:8000'),
        }
        
        # Create notification
        notification_type = 'org_join_approved' if join_request.status == 'APPROVED' else 'org_join_rejected'
        Notification.objects.create(
            user=join_request.user,
            organization=join_request.organization,
            notification_type=notification_type,
            title=f"Join request {join_request.get_status_display().lower()}",
            message=f"Your request to join {join_request.organization.name} has been {join_request.get_status_display().lower()}",
            metadata={
                'join_request_id': str(join_request.id),
                'status': join_request.status,
                'review_message': join_request.review_message,
            }
        )
        
        # Send email
        template_name = f"emails/organization_join_{join_request.status.lower()}.html"
        html_message = render_to_string(template_name, context)
        plain_message = strip_tags(html_message)
        
        send_mail(
            subject=subject,
            message=plain_message,
            from_email=getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@example.com'),
            recipient_list=[join_request.user.email],
            html_message=html_message,
            fail_silently=True,
        )
    except Exception as e:
        print(f"Failed to send join decision notification: {e}")


@receiver(post_save, sender=OrganizationJoinRequest)
def organization_join_request_created(sender, instance, created, **kwargs):
    """
    Send notifications when a join request is created or updated.
    """
    if created:
        send_join_request_notification(instance)
    else:
        # Check if status changed from PENDING to APPROVED/REJECTED
        if instance.status in ['APPROVED', 'REJECTED']:
            send_join_decision_notification(instance)
            
            # If approved, create membership
            if instance.status == 'APPROVED':
                OrganizationMembership.objects.get_or_create(
                    organization=instance.organization,
                    user=instance.user,
                    defaults={'role': OrganizationMembership.MembershipRole.MEMBER}
                )