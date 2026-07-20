from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from apps.billing.choices import (
    BillingInterval,
    InvoiceStatus,
    LedgerEventType,
    SubscriptionStatus,
)
from apps.billing.exceptions import (
    BusinessRuleError,
    NotFoundError,
)
from apps.billing.repositories.invoice_repository import (
    InvoiceRepository,
)
from apps.billing.repositories.subscription_repository import (
    SubscriptionRepository,
)
from apps.billing.services.ledger_service import (
    LedgerService,
)


class InvoiceService:
    @staticmethod
    @transaction.atomic
    def generate(validated_data):
        subscription = (
            SubscriptionRepository.get(
                validated_data[
                    "subscription_id"
                ]
            )
        )

        if not subscription:
            raise NotFoundError(
                "Subscription not found."
            )

        if (
            subscription.status
            != SubscriptionStatus.ACTIVE
        ):
            raise BusinessRuleError(
                "Invoice can only be "
                "generated for an active "
                "subscription."
            )

        now = timezone.now()

        period_start = (
            validated_data.get(
                "period_start",
                now,
            )
        )

        period_end = (
            validated_data.get(
                "period_end"
            )
        )

        if not period_end:
            if (
                subscription.plan
                .billing_interval
                == BillingInterval.YEARLY
            ):
                billing_days = 365

            else:
                billing_days = 30

            period_end = (
                period_start
                + timedelta(
                    days=billing_days
                )
            )

        due_date = validated_data.get(
            "due_date",
            now + timedelta(days=7),
        )

        invoice = (
            InvoiceRepository.create(
                subscription=subscription,
                customer=(
                    subscription.customer
                ),
                amount_due=(
                    subscription
                    .plan_price_snapshot
                ),
                amount_paid=0,
                currency=(
                    subscription
                    .currency_snapshot
                ),
                status=(
                    InvoiceStatus.ISSUED
                ),
                period_start=period_start,
                period_end=period_end,
                due_date=due_date,
            )
        )

        LedgerService.create_entry(
            customer=(
                subscription.customer
            ),
            invoice=invoice,
            event_type=(
                LedgerEventType
                .INVOICE_CREATED
            ),
            amount=invoice.amount_due,
            currency=invoice.currency,
            reference_id=(
                f"invoice:{invoice.id}:"
                f"created"
            ),
            description=(
                "Invoice generated from "
                "subscription price snapshot."
            ),
        )

        return invoice

    @staticmethod
    def list():
        return InvoiceRepository.list()

    @staticmethod
    def get(invoice_id):
        invoice = (
            InvoiceRepository.get(
                invoice_id
            )
        )

        if not invoice:
            raise NotFoundError(
                "Invoice not found."
            )

        return invoice