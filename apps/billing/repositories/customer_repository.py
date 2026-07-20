from apps.billing.models import Customer


class CustomerRepository:
    @staticmethod
    def list():
        return Customer.objects.all()

    @staticmethod
    def get(customer_id):
        return Customer.objects.filter(
            id=customer_id
        ).first()

    @staticmethod
    def get_by_email(email):
        return Customer.objects.filter(
            email__iexact=email
        ).first()

    @staticmethod
    def create(**data):
        return Customer.objects.create(
            **data
        )