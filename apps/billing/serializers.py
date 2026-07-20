from decimal import Decimal

from rest_framework import serializers

from .choices import PaymentStatus
from .models import (
    Customer,
    Invoice,
    LedgerEntry,
    PaymentAttempt,
    Plan,
    Subscription,
)


class PlanSerializer(
    serializers.ModelSerializer
):
    class Meta:
        model = Plan

        fields = [
            "id",
            "name",
            "price",
            "currency",
            "billing_interval",
            "is_active",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
        ]

    def validate_price(self, value):
        if value <= Decimal("0"):
            raise serializers.ValidationError(
                "Plan price must be "
                "greater than 0."
            )

        return value

    def validate_currency(self, value):
        return value.upper()


class CustomerSerializer(
    serializers.ModelSerializer
):
    class Meta:
        model = Customer

        fields = [
            "id",
            "name",
            "email",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
        ]


class SubscriptionCreateSerializer(
    serializers.Serializer
):
    customer_id = serializers.IntegerField()
    plan_id = serializers.IntegerField()


class SubscriptionSerializer(
    serializers.ModelSerializer
):
    customer_id = serializers.IntegerField(
        read_only=True
    )

    plan_id = serializers.IntegerField(
        read_only=True
    )

    class Meta:
        model = Subscription

        fields = [
            "id",
            "customer_id",
            "plan_id",
            "status",
            "started_at",
            "cancelled_at",
            "plan_price_snapshot",
            "currency_snapshot",
            "created_at",
        ]


class InvoiceGenerateSerializer(
    serializers.Serializer
):
    subscription_id = (
        serializers.IntegerField()
    )

    period_start = (
        serializers.DateTimeField(
            required=False
        )
    )

    period_end = (
        serializers.DateTimeField(
            required=False
        )
    )

    due_date = (
        serializers.DateTimeField(
            required=False
        )
    )

    def validate(self, attrs):
        period_start = attrs.get(
            "period_start"
        )

        period_end = attrs.get(
            "period_end"
        )

        if bool(period_start) != bool(
            period_end
        ):
            raise serializers.ValidationError(
                "period_start and period_end "
                "must be provided together."
            )

        if (
            period_start
            and period_end
            and period_end <= period_start
        ):
            raise serializers.ValidationError(
                "period_end must be after "
                "period_start."
            )

        return attrs


class InvoiceSerializer(
    serializers.ModelSerializer
):
    subscription_id = (
        serializers.IntegerField(
            read_only=True
        )
    )

    customer_id = (
        serializers.IntegerField(
            read_only=True
        )
    )

    class Meta:
        model = Invoice

        fields = [
            "id",
            "subscription_id",
            "customer_id",
            "amount_due",
            "amount_paid",
            "currency",
            "status",
            "period_start",
            "period_end",
            "due_date",
            "created_at",
        ]


class PaymentCreateSerializer(
    serializers.Serializer
):
    amount = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    currency = serializers.CharField(
        min_length=3,
        max_length=3,
    )

    status = serializers.ChoiceField(
        choices=PaymentStatus.choices
    )

    provider_reference = (
        serializers.CharField(
            max_length=255
        )
    )

    failure_reason = serializers.CharField(
        required=False,
        allow_blank=True,
        allow_null=True,
    )

    def validate_amount(self, value):
        if value <= Decimal("0"):
            raise serializers.ValidationError(
                "Payment amount must be "
                "greater than 0."
            )

        return value

    def validate_currency(self, value):
        return value.upper()


class PaymentAttemptSerializer(
    serializers.ModelSerializer
):
    invoice_id = serializers.IntegerField(
        read_only=True
    )

    class Meta:
        model = PaymentAttempt

        fields = [
            "id",
            "invoice_id",
            "amount",
            "currency",
            "status",
            "provider_reference",
            "failure_reason",
            "created_at",
        ]


class LedgerEntrySerializer(
    serializers.ModelSerializer
):
    customer_id = serializers.IntegerField(
        read_only=True
    )

    invoice_id = serializers.IntegerField(
        read_only=True,
        allow_null=True,
    )

    class Meta:
        model = LedgerEntry

        fields = [
            "id",
            "customer_id",
            "invoice_id",
            "event_type",
            "amount",
            "currency",
            "reference_id",
            "description",
            "created_at",
        ]