from django.db import transaction

from apps.billing.exceptions import (
    ConflictError,
)
from apps.billing.repositories.customer_repository import (
    CustomerRepository,
)


class CustomerService:
    @staticmethod
    @transaction.atomic
    def create(validated_data):
        email = validated_data[
            "email"
        ].lower()

        existing_customer = (
            CustomerRepository
            .get_by_email(email)
        )

        if existing_customer:
            raise ConflictError(
                "Customer email must "
                "be unique."
            )

        validated_data["email"] = email

        customer = (
            CustomerRepository.create(
                **validated_data
            )
        )

        return customer

    @staticmethod
    def list():
        return CustomerRepository.list()