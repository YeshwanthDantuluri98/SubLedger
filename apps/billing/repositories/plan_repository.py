from apps.billing.models import Plan


class PlanRepository:
    @staticmethod
    def list():
        return Plan.objects.all()

    @staticmethod
    def get(plan_id):
        return Plan.objects.filter(
            id=plan_id
        ).first()

    @staticmethod
    def get_by_name(name):
        return Plan.objects.filter(
            name=name
        ).first()

    @staticmethod
    def create(**data):
        return Plan.objects.create(
            **data
        )