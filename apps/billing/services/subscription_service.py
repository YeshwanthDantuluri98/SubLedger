from django.db import (
    IntegrityError,
    transaction,
)
from django.utils import timezone

from apps.billing.choices import (
    SubscriptionStatus,
)
from apps.billing.exceptions import (
    BusinessRuleError,
    ConflictError,
    NotFoundError,
)
from apps.billing.repositories.customer_repository import (
    CustomerRepository,
)
from apps.billing.repositories.plan_repository import (
    PlanRepository,
)
from apps.billing.repositories.subscription_repository import (
    SubscriptionRepository,
)


class SubscriptionService:
    @staticmethod
    @transaction.atomic
    def create(validated_data):
        customer = (
            CustomerRepository.get(
                validated_data[
                    "customer_id"
                ]
            )
        )

        if not customer:
            raise NotFoundError(
                "Customer not found."
            )

        plan = PlanRepository.get(
            validated_data["plan_id"]
        )

        if not plan:
            raise NotFoundError(
                "Plan not found."
            )

        if not plan.is_active:
            raise BusinessRuleError(
                "A subscription cannot be "
                "created for an inactive plan."
            )

        existing_subscription = (
            SubscriptionRepository
            .get_active_for_customer_plan(
                customer.id,
                plan.id,
            )
        )

        if existing_subscription:
            raise ConflictError(
                "Customer already has an "
                "active subscription to "
                "this plan."
            )

        try:
            subscription = (
                SubscriptionRepository.create(
                    customer=customer,
                    plan=plan,
                    status=(
                        SubscriptionStatus
                        .ACTIVE
                    ),
                    plan_price_snapshot=(
                        plan.price
                    ),
                    currency_snapshot=(
                        plan.currency
                    ),
                )
            )

        except IntegrityError as exc:
            raise ConflictError(
                "Customer already has an "
                "active subscription to "
                "this plan."
            ) from exc

        return subscription

    @staticmethod
    def list():
        return (
            SubscriptionRepository.list()
        )

    @staticmethod
    @transaction.atomic
    def cancel(subscription_id):
        subscription = (
            SubscriptionRepository.get(
                subscription_id
            )
        )

        if not subscription:
            raise NotFoundError(
                "Subscription not found."
            )

        if (
            subscription.status
            == SubscriptionStatus.CANCELLED
        ):
            raise BusinessRuleError(
                "Subscription is already "
                "cancelled."
            )

        subscription.status = (
            SubscriptionStatus.CANCELLED
        )

        subscription.cancelled_at = (
            timezone.now()
        )

        subscription.save(
            update_fields=[
                "status",
                "cancelled_at",
            ]
        )

        return subscription