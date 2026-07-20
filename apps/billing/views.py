from rest_framework import status
from rest_framework.response import (
    Response,
)
from rest_framework.views import APIView

from .serializers import (
    CustomerSerializer,
    InvoiceGenerateSerializer,
    InvoiceSerializer,
    LedgerEntrySerializer,
    PaymentAttemptSerializer,
    PaymentCreateSerializer,
    PlanSerializer,
    SubscriptionCreateSerializer,
    SubscriptionSerializer,
)
from .services.customer_service import (
    CustomerService,
)
from .services.invoice_service import (
    InvoiceService,
)
from .services.ledger_service import (
    LedgerService,
)
from .services.payment_service import (
    PaymentService,
)
from .services.plan_service import (
    PlanService,
)
from .services.subscription_service import (
    SubscriptionService,
)


class HealthView(APIView):
    def get(self, request):
        return Response(
            {
                "status": "ok",
                "service": "SubLedger",
            }
        )


class PlanListCreateView(APIView):
    def get(self, request):
        plans = PlanService.list()

        serializer = PlanSerializer(
            plans,
            many=True,
        )

        return Response(
            serializer.data
        )

    def post(self, request):
        serializer = PlanSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        plan = PlanService.create(
            serializer.validated_data
        )

        response_serializer = (
            PlanSerializer(plan)
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )


class PlanDetailView(APIView):
    def patch(
        self,
        request,
        plan_id,
    ):
        serializer = PlanSerializer(
            data=request.data,
            partial=True,
        )

        serializer.is_valid(
            raise_exception=True
        )

        plan = PlanService.update(
            plan_id,
            serializer.validated_data,
        )

        return Response(
            PlanSerializer(plan).data
        )


class CustomerListCreateView(
    APIView
):
    def get(self, request):
        customers = (
            CustomerService.list()
        )

        serializer = CustomerSerializer(
            customers,
            many=True,
        )

        return Response(
            serializer.data
        )

    def post(self, request):
        serializer = CustomerSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        customer = (
            CustomerService.create(
                serializer.validated_data
            )
        )

        return Response(
            CustomerSerializer(
                customer
            ).data,
            status=status.HTTP_201_CREATED,
        )


class SubscriptionListCreateView(
    APIView
):
    def get(self, request):
        subscriptions = (
            SubscriptionService.list()
        )

        serializer = (
            SubscriptionSerializer(
                subscriptions,
                many=True,
            )
        )

        return Response(
            serializer.data
        )

    def post(self, request):
        serializer = (
            SubscriptionCreateSerializer(
                data=request.data
            )
        )

        serializer.is_valid(
            raise_exception=True
        )

        subscription = (
            SubscriptionService.create(
                serializer.validated_data
            )
        )

        return Response(
            SubscriptionSerializer(
                subscription
            ).data,
            status=status.HTTP_201_CREATED,
        )


class SubscriptionCancelView(
    APIView
):
    def post(
        self,
        request,
        subscription_id,
    ):
        subscription = (
            SubscriptionService.cancel(
                subscription_id
            )
        )

        return Response(
            SubscriptionSerializer(
                subscription
            ).data
        )


class InvoiceListView(APIView):
    def get(self, request):
        invoices = (
            InvoiceService.list()
        )

        return Response(
            InvoiceSerializer(
                invoices,
                many=True,
            ).data
        )


class InvoiceGenerateView(APIView):
    def post(self, request):
        serializer = (
            InvoiceGenerateSerializer(
                data=request.data
            )
        )

        serializer.is_valid(
            raise_exception=True
        )

        invoice = (
            InvoiceService.generate(
                serializer.validated_data
            )
        )

        return Response(
            InvoiceSerializer(
                invoice
            ).data,
            status=status.HTTP_201_CREATED,
        )


class InvoiceDetailView(APIView):
    def get(
        self,
        request,
        invoice_id,
    ):
        invoice = InvoiceService.get(
            invoice_id
        )

        return Response(
            InvoiceSerializer(
                invoice
            ).data
        )


class PaymentCreateView(APIView):
    def post(
        self,
        request,
        invoice_id,
    ):
        serializer = (
            PaymentCreateSerializer(
                data=request.data
            )
        )

        serializer.is_valid(
            raise_exception=True
        )

        payment_attempt, invoice = (
            PaymentService.record(
                invoice_id,
                serializer.validated_data,
            )
        )

        return Response(
            {
                "payment_attempt": (
                    PaymentAttemptSerializer(
                        payment_attempt
                    ).data
                ),
                "invoice": (
                    InvoiceSerializer(
                        invoice
                    ).data
                ),
            },
            status=status.HTTP_201_CREATED,
        )


class CustomerLedgerView(APIView):
    def get(
        self,
        request,
        customer_id,
    ):
        ledger_entries = (
            LedgerService
            .list_by_customer(
                customer_id
            )
        )

        serializer = (
            LedgerEntrySerializer(
                ledger_entries,
                many=True,
            )
        )

        return Response(
            serializer.data
        )