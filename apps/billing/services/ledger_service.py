from apps.billing.repositories.ledger_repository import (
    LedgerRepository,
)


class LedgerService:
    @staticmethod
    def create_entry(**data):
        return LedgerRepository.create(
            **data
        )

    @staticmethod
    def list_by_customer(
        customer_id,
    ):
        return (
            LedgerRepository
            .list_by_customer(
                customer_id
            )
        )