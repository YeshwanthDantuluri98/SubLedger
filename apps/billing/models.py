from decimal import Decimal

from django.core.validators import (
    MinValueValidator,
)
from django.db import models

from .choices import (
    BillingInterval,
    InvoiceStatus,
    LedgerEventType,
    PaymentStatus,
    SubscriptionStatus,
)


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        abstract = True


class Plan(TimeStampedModel):
    name = models.CharField(
        max_length=120,
        unique=True,
    )

    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[
            MinValueValidator(
                Decimal("0.01")
            )
        ],
    )

    currency = models.CharField(
        max_length=3,
        default="INR",
    )

    billing_interval = models.CharField(
        max_length=20,
        choices=BillingInterval.choices,
        default=BillingInterval.MONTHLY,
    )

    is_active = models.BooleanField(
        default=True
    )

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name


class Customer(TimeStampedModel):
    name = models.CharField(
        max_length=120
    )

    email = models.EmailField(
        unique=True
    )

    class Meta:
        ordering = ["id"]

    def save(self, *args, **kwargs):
        self.email = self.email.lower()

        super().save(
            *args,
            **kwargs,
        )

    def __str__(self):
        return self.email


class Subscription(TimeStampedModel):
    customer = models.ForeignKey(
        Customer,
        related_name="subscriptions",
        on_delete=models.PROTECT,
    )

    plan = models.ForeignKey(
        Plan,
        related_name="subscriptions",
        on_delete=models.PROTECT,
    )

    status = models.CharField(
        max_length=20,
        choices=SubscriptionStatus.choices,
        default=SubscriptionStatus.ACTIVE,
    )

    started_at = models.DateTimeField(
        auto_now_add=True
    )

    cancelled_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    plan_price_snapshot = (
        models.DecimalField(
            max_digits=12,
            decimal_places=2,
        )
    )

    currency_snapshot = (
        models.CharField(
            max_length=3
        )
    )

    class Meta:
        ordering = ["id"]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "customer",
                    "plan",
                ],
                condition=models.Q(
                    status=(
                        SubscriptionStatus
                        .ACTIVE
                    )
                ),
                name=(
                    "unique_active_subscription_"
                    "per_customer_plan"
                ),
            )
        ]

    def __str__(self):
        return (
            f"{self.customer.email} - "
            f"{self.plan.name}"
        )


class Invoice(TimeStampedModel):
    subscription = models.ForeignKey(
        Subscription,
        related_name="invoices",
        on_delete=models.PROTECT,
    )

    customer = models.ForeignKey(
        Customer,
        related_name="invoices",
        on_delete=models.PROTECT,
    )

    amount_due = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    amount_paid = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
    )

    currency = models.CharField(
        max_length=3
    )

    status = models.CharField(
        max_length=30,
        choices=InvoiceStatus.choices,
        default=InvoiceStatus.ISSUED,
    )

    period_start = models.DateTimeField()
    period_end = models.DateTimeField()
    due_date = models.DateTimeField()

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return (
            f"Invoice #{self.id} - "
            f"{self.status}"
        )


class PaymentAttempt(TimeStampedModel):
    invoice = models.ForeignKey(
        Invoice,
        related_name="payment_attempts",
        on_delete=models.PROTECT,
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    currency = models.CharField(
        max_length=3
    )

    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
    )

    provider_reference = (
        models.CharField(
            max_length=255,
            unique=True,
        )
    )

    failure_reason = models.TextField(
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.provider_reference


class LedgerEntry(TimeStampedModel):
    customer = models.ForeignKey(
        Customer,
        related_name="ledger_entries",
        on_delete=models.PROTECT,
    )

    invoice = models.ForeignKey(
        Invoice,
        related_name="ledger_entries",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )

    event_type = models.CharField(
        max_length=50,
        choices=LedgerEventType.choices,
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    currency = models.CharField(
        max_length=3
    )

    reference_id = models.CharField(
        max_length=255,
        unique=True,
    )

    description = models.TextField(
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["id"]

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError(
                "Ledger entries are append-only "
                "and cannot be modified."
            )

        super().save(
            *args,
            **kwargs,
        )

    def delete(self, *args, **kwargs):
        raise ValueError(
            "Ledger entries are append-only "
            "and cannot be deleted."
        )

    def __str__(self):
        return self.reference_id