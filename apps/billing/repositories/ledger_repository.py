from apps.billing.models import (
    LedgerEntry,
)


class LedgerRepository:
    @staticmethod
    def create(**data):
        return LedgerEntry.objects.create(
            **data
        )

    @staticmethod
    def list_by_customer(
        customer_id,
    ):
        return (
            LedgerEntry.objects
            .filter(
                customer_id=customer_id
            )
            .select_related(
                "invoice"
            )
        )