from django.db import models
from django.utils.translation import gettext_lazy as _
import uuid
from organizations.models import Organization
from djstripe.models import Customer, Subscription, Product, Price
from django.db.models import Sum                  
from django.apps import apps             

class Plan(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    stripe_product = models.OneToOneField(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text=_("The related Stripe Product for this plan.")
    )
    max_projects = models.PositiveIntegerField(default=5)
    max_members = models.PositiveIntegerField(default=5)
    storage_gb = models.PositiveIntegerField(default=1)
    monthly_price_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text=_("Monthly price in USD"))
    annual_price_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text=_("Annual price in USD"))
    is_default = models.BooleanField(default=False, help_text=_("Is this the default free plan?"))

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']

class OrganizationBilling(models.Model):
    organization = models.OneToOneField(Organization, on_delete=models.CASCADE, related_name='billing')
    stripe_customer = models.ForeignKey(
        Customer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text=_("The Stripe Customer object for this organization.")
    )
    current_subscription = models.ForeignKey(
        Subscription,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text=_("The active Stripe Subscription for this organization.")
    )
    current_plan = models.ForeignKey(
        Plan,
        on_delete=models.SET_DEFAULT,
        default=None,
        null=True,
        blank=True,
        related_name='organizations'
    )
    current_storage_bytes = models.BigIntegerField(default=0, help_text=_("Current storage used by the organization in bytes."))

    def __str__(self):
        return f"Billing for {self.organization.name}"

    @property
    def has_active_subscription(self):
        return self.current_subscription and self.current_subscription.is_active

    @property
    def get_max_projects(self):
        return self.current_plan.max_projects if self.current_plan else 0

    @property
    def get_max_members(self):
        return self.current_plan.max_members if self.current_plan else 0

    @property
    def get_storage_gb(self):
        return self.current_plan.storage_gb if self.current_plan else 0

    @property
    def get_max_storage_bytes(self):
        return self.current_plan.storage_gb * 1024 * 1024 * 1024 if self.current_plan else 0

    @property
    def storage_percentage_used(self):
        max_bytes = self.get_max_storage_bytes
        if max_bytes == 0:
            return 0
        return (self.current_storage_bytes / max_bytes) * 100

    def update_storage_usage(self):
                                                                         
        Attachment = apps.get_model('comments', 'Attachment')
        total_size = Attachment.objects.filter(organization=self.organization).aggregate(Sum('file_size'))['file_size__sum']
        self.current_storage_bytes = total_size if total_size is not None else 0
        self.save()