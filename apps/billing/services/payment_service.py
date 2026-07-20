from decimal import Decimal

from django.db import transaction

from apps.billing.choices import (
    InvoiceStatus,
    LedgerEventType,
    PaymentStatus,
)
from apps.billing.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError,
)
from apps.billing.repositories.invoice_repository import (
    InvoiceRepository,
)
from apps.billing.repositories.payment_repository import (
    PaymentAttemptRepository,
)
from apps.billing.services.ledger_service import (
    LedgerService,
)


class PaymentService:
    @staticmethod
    @transaction.atomic
    def record(
        invoice_id,
        validated_data,
    ):
        invoice = InvoiceRepository.get(
            invoice_id,
            for_update=True,
        )

        if not invoice:
            raise NotFoundError(
                "Invoice not found."
            )

        provider_reference = (
            validated_data[
                "provider_reference"
            ]
        )

        existing_attempt = (
            PaymentAttemptRepository
            .get_by_provider_reference(
                provider_reference
            )
        )

        if existing_attempt:
            raise ConflictError(
                "provider_reference "
                "must be unique."
            )

        payment_currency = (
            validated_data["currency"]
        )

        if payment_currency != (
            invoice.currency
        ):
            raise BusinessRuleError(
                "Payment currency must "
                "match invoice currency."
            )

        amount = validated_data[
            "amount"
        ]

        payment_status = (
            validated_data["status"]
        )

        failure_reason = (
            validated_data.get(
                "failure_reason"
            )
        )

        remaining_amount = (
            Decimal(invoice.amount_due)
            - Decimal(
                invoice.amount_paid
            )
        )

        if (
            payment_status
            == PaymentStatus.SUCCESS
        ):
            if (
                invoice.status
                == InvoiceStatus.PAID
            ):
                raise BusinessRuleError(
                    "Invoice is already "
                    "fully paid."
                )

            if amount > remaining_amount:
                raise BusinessRuleError(
                    "A successful payment "
                    "cannot exceed the "
                    "remaining unpaid amount."
                )

        elif not failure_reason:
            raise BusinessRuleError(
                "failure_reason is required "
                "for failed payments."
            )

        payment_attempt = (
            PaymentAttemptRepository.create(
                invoice=invoice,
                amount=amount,
                currency=payment_currency,
                status=payment_status,
                provider_reference=(
                    provider_reference
                ),
                failure_reason=(
                    failure_reason
                ),
            )
        )

        if (
            payment_status
            == PaymentStatus.SUCCESS
        ):
            invoice.amount_paid = (
                Decimal(
                    invoice.amount_paid
                )
                + amount
            )

            if (
                invoice.amount_paid
                == invoice.amount_due
            ):
                invoice.status = (
                    InvoiceStatus.PAID
                )

            else:
                invoice.status = (
                    InvoiceStatus
                    .PARTIALLY_PAID
                )

            invoice.save(
                update_fields=[
                    "amount_paid",
                    "status",
                ]
            )

            event_type = (
                LedgerEventType
                .PAYMENT_SUCCESS
            )

            description = (
                "Successful payment "
                "recorded."
            )

        else:
            event_type = (
                LedgerEventType
                .PAYMENT_FAILURE
            )

            description = failure_reason

        LedgerService.create_entry(
            customer=invoice.customer,
            invoice=invoice,
            event_type=event_type,
            amount=amount,
            currency=payment_currency,
            reference_id=(
                f"payment:"
                f"{provider_reference}"
            ),
            description=description,
        )

        invoice.refresh_from_db()

        return (
            payment_attempt,
            invoice,
        )