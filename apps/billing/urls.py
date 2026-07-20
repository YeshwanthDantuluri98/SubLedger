from django.urls import path

from .views import (
    CustomerLedgerView,
    CustomerListCreateView,
    HealthView,
    InvoiceDetailView,
    InvoiceGenerateView,
    InvoiceListView,
    PaymentCreateView,
    PlanDetailView,
    PlanListCreateView,
    SubscriptionCancelView,
    SubscriptionListCreateView,
)


urlpatterns = [
    path(
        "health/",
        HealthView.as_view(),
        name="health",
    ),

    path(
        "plans/",
        PlanListCreateView.as_view(),
        name="plan-list-create",
    ),

    path(
        "plans/<int:plan_id>/",
        PlanDetailView.as_view(),
        name="plan-detail",
    ),

    path(
        "customers/",
        CustomerListCreateView.as_view(),
        name="customer-list-create",
    ),

    path(
        "subscriptions/",
        SubscriptionListCreateView.as_view(),
        name="subscription-list-create",
    ),

    path(
        (
            "subscriptions/"
            "<int:subscription_id>/"
            "cancel/"
        ),
        SubscriptionCancelView.as_view(),
        name="subscription-cancel",
    ),

    path(
        "invoices/",
        InvoiceListView.as_view(),
        name="invoice-list",
    ),

    path(
        "invoices/generate/",
        InvoiceGenerateView.as_view(),
        name="invoice-generate",
    ),

    path(
        "invoices/<int:invoice_id>/",
        InvoiceDetailView.as_view(),
        name="invoice-detail",
    ),

    path(
        (
            "invoices/"
            "<int:invoice_id>/"
            "payments/"
        ),
        PaymentCreateView.as_view(),
        name="payment-create",
    ),

    path(
        (
            "customers/"
            "<int:customer_id>/"
            "ledger/"
        ),
        CustomerLedgerView.as_view(),
        name="customer-ledger",
    ),
]