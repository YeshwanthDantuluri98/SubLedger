from django.db import models


class SubscriptionStatus(
    models.TextChoices
):
    ACTIVE = "active", "Active"
    CANCELLED = "cancelled", "Cancelled"


class InvoiceStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    ISSUED = "issued", "Issued"

    PARTIALLY_PAID = (
        "partially_paid",
        "Partially Paid",
    )

    PAID = "paid", "Paid"


class PaymentStatus(models.TextChoices):
    SUCCESS = "success", "Success"
    FAILED = "failed", "Failed"


class LedgerEventType(
    models.TextChoices
):
    INVOICE_CREATED = (
        "invoice_created",
        "Invoice Created",
    )

    PAYMENT_SUCCESS = (
        "payment_success",
        "Payment Success",
    )

    PAYMENT_FAILURE = (
        "payment_failure",
        "Payment Failure",
    )


class BillingInterval(
    models.TextChoices
):
    MONTHLY = "monthly", "Monthly"
    YEARLY = "yearly", "Yearly"