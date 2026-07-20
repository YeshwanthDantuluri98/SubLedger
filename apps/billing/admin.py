from django.contrib import admin

from .models import (
    Customer,
    Invoice,
    LedgerEntry,
    PaymentAttempt,
    Plan,
    Subscription,
)


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "price",
        "currency",
        "billing_interval",
        "is_active",
    )

    search_fields = (
        "name",
    )

    list_filter = (
        "is_active",
        "billing_interval",
    )


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "email",
        "created_at",
    )

    search_fields = (
        "name",
        "email",
    )


@admin.register(Subscription)
class SubscriptionAdmin(
    admin.ModelAdmin
):
    list_display = (
        "id",
        "customer",
        "plan",
        "status",
        "plan_price_snapshot",
        "currency_snapshot",
    )

    list_filter = (
        "status",
    )


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "customer",
        "amount_due",
        "amount_paid",
        "currency",
        "status",
        "due_date",
    )

    list_filter = (
        "status",
        "currency",
    )


@admin.register(PaymentAttempt)
class PaymentAttemptAdmin(
    admin.ModelAdmin
):
    list_display = (
        "id",
        "invoice",
        "amount",
        "currency",
        "status",
        "provider_reference",
    )

    list_filter = (
        "status",
    )


@admin.register(LedgerEntry)
class LedgerEntryAdmin(
    admin.ModelAdmin
):
    list_display = (
        "id",
        "customer",
        "invoice",
        "event_type",
        "amount",
        "currency",
        "reference_id",
    )

    list_filter = (
        "event_type",
    )

    search_fields = (
        "reference_id",
    )

    readonly_fields = (
        "customer",
        "invoice",
        "event_type",
        "amount",
        "currency",
        "reference_id",
        "description",
        "created_at",
    )

    def has_add_permission(
        self,
        request,
    ):
        return False

    def has_change_permission(
        self,
        request,
        obj=None,
    ):
        return False

    def has_delete_permission(
        self,
        request,
        obj=None,
    ):
        return False