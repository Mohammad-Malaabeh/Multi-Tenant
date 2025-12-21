                                               

import django.db.models.deletion
import uuid
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("djstripe", "0002_2_10"),
        ("organizations", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Plan",
            fields=[
                (
                    "id",
                    models.UUIDField(
                        default=uuid.uuid4,
                        editable=False,
                        primary_key=True,
                        serialize=False,
                    ),
                ),
                ("name", models.CharField(max_length=100, unique=True)),
                ("slug", models.SlugField(max_length=100, unique=True)),
                ("description", models.TextField(blank=True)),
                ("max_projects", models.PositiveIntegerField(default=5)),
                ("max_members", models.PositiveIntegerField(default=5)),
                ("storage_gb", models.PositiveIntegerField(default=1)),
                (
                    "is_default",
                    models.BooleanField(
                        default=False, help_text="Is this the default free plan?"
                    ),
                ),
                (
                    "stripe_product",
                    models.OneToOneField(
                        blank=True,
                        help_text="The related Stripe Product for this plan.",
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        to="djstripe.product",
                    ),
                ),
            ],
            options={
                "ordering": ["name"],
            },
        ),
        migrations.CreateModel(
            name="OrganizationBilling",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "current_storage_bytes",
                    models.BigIntegerField(
                        default=0,
                        help_text="Current storage used by the organization in bytes.",
                    ),
                ),
                (
                    "current_subscription",
                    models.ForeignKey(
                        blank=True,
                        help_text="The active Stripe Subscription for this organization.",
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        to="djstripe.subscription",
                    ),
                ),
                (
                    "organization",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="billing",
                        to="organizations.organization",
                    ),
                ),
                (
                    "stripe_customer",
                    models.ForeignKey(
                        blank=True,
                        help_text="The Stripe Customer object for this organization.",
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        to="djstripe.customer",
                    ),
                ),
                (
                    "current_plan",
                    models.ForeignKey(
                        blank=True,
                        default=None,
                        null=True,
                        on_delete=django.db.models.deletion.SET_DEFAULT,
                        related_name="organizations",
                        to="billing.plan",
                    ),
                ),
            ],
        ),
    ]
