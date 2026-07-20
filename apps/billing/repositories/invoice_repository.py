from apps.billing.models import Invoice


class InvoiceRepository:
    @staticmethod
    def list():
        return (
            Invoice.objects
            .select_related(
                "subscription",
                "customer",
            )
            .all()
        )

    @staticmethod
    def get(
        invoice_id,
        for_update=False,
    ):
        queryset = (
            Invoice.objects
            .select_related(
                "subscription",
                "customer",
            )
        )

        if for_update:
            queryset = (
                queryset.select_for_update()
            )

        return queryset.filter(
            id=invoice_id
        ).first()

    @staticmethod
    def create(**data):
        return Invoice.objects.create(
            **data
        )