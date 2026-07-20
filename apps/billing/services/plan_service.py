from django.db import transaction

from apps.billing.exceptions import (
    ConflictError,
    NotFoundError,
)
from apps.billing.repositories.plan_repository import (
    PlanRepository,
)


class PlanService:
    @staticmethod
    @transaction.atomic
    def create(validated_data):
        existing_plan = (
            PlanRepository.get_by_name(
                validated_data["name"]
            )
        )

        if existing_plan:
            raise ConflictError(
                "A plan with this name "
                "already exists."
            )

        plan = PlanRepository.create(
            **validated_data
        )

        return plan

    @staticmethod
    def list():
        return PlanRepository.list()

    @staticmethod
    @transaction.atomic
    def update(
        plan_id,
        validated_data,
    ):
        plan = PlanRepository.get(
            plan_id
        )

        if not plan:
            raise NotFoundError(
                "Plan not found."
            )

        for field, value in (
            validated_data.items()
        ):
            setattr(
                plan,
                field,
                value,
            )

        plan.full_clean()
        plan.save()

        return plan