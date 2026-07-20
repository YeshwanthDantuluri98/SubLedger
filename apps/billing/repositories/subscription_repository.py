from apps.billing.choices import (
    SubscriptionStatus,
)
from apps.billing.models import (
    Subscription,
)


class SubscriptionRepository:
    @staticmethod
    def list():
        return (
            Subscription.objects
            .select_related(
                "customer",
                "plan",
            )
            .all()
        )

    @staticmethod
    def get(subscription_id):
        return (
            Subscription.objects
            .select_related(
                "customer",
                "plan",
            )
            .filter(
                id=subscription_id
            )
            .first()
        )

    @staticmethod
    def get_active_for_customer_plan(
        customer_id,
        plan_id,
    ):
        return Subscription.objects.filter(
            customer_id=customer_id,
            plan_id=plan_id,
            status=(
                SubscriptionStatus.ACTIVE
            ),
        ).first()

    @staticmethod
    def create(**data):
        return Subscription.objects.create(
            **data
        )