from apps.billing.models import (
    PaymentAttempt,
)


class PaymentAttemptRepository:
    @staticmethod
    def get_by_provider_reference(
        reference,
    ):
        return (
            PaymentAttempt.objects
            .filter(
                provider_reference=reference
            )
            .first()
        )

    @staticmethod
    def create(**data):
        return (
            PaymentAttempt.objects
            .create(**data)
        )