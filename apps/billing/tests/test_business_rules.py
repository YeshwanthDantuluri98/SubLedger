from decimal import Decimal

from rest_framework.test import (
    APITestCase,
)


class SubLedgerBusinessRuleTests(
    APITestCase
):
    def create_plan(
        self,
        **overrides,
    ):
        payload = {
            "name": "Growth",
            "price": "1000.00",
            "currency": "INR",
            "billing_interval": "monthly",
            "is_active": True,
        }

        payload.update(overrides)

        return self.client.post(
            "/api/v1/plans/",
            payload,
            format="json",
        )

    def create_customer(
        self,
        email="user@example.com",
    ):
        return self.client.post(
            "/api/v1/customers/",
            {
                "name": "Nitish",
                "email": email,
            },
            format="json",
        )

    def seed_invoice(self):
        plan_response = (
            self.create_plan()
        )

        plan = plan_response.json()

        customer_response = (
            self.create_customer()
        )

        customer = (
            customer_response.json()
        )

        subscription_response = (
            self.client.post(
                "/api/v1/subscriptions/",
                {
                    "customer_id": (
                        customer["id"]
                    ),
                    "plan_id": plan["id"],
                },
                format="json",
            )
        )

        subscription = (
            subscription_response.json()
        )

        invoice_response = (
            self.client.post(
                (
                    "/api/v1/invoices/"
                    "generate/"
                ),
                {
                    "subscription_id": (
                        subscription["id"]
                    )
                },
                format="json",
            )
        )

        invoice = invoice_response.json()

        return (
            plan,
            customer,
            subscription,
            invoice,
        )

    def test_plan_price_must_be_positive(
        self,
    ):
        response = self.create_plan(
            price="0"
        )

        self.assertEqual(
            response.status_code,
            400,
        )

    def test_customer_email_unique(
        self,
    ):
        first_response = (
            self.create_customer()
        )

        self.assertEqual(
            first_response.status_code,
            201,
        )

        second_response = (
            self.create_customer()
        )

        self.assertEqual(
            second_response.status_code,
            409,
        )

    def test_cannot_subscribe_to_inactive_plan(
        self,
    ):
        plan = self.create_plan(
            is_active=False
        ).json()

        customer = (
            self.create_customer().json()
        )

        response = self.client.post(
            "/api/v1/subscriptions/",
            {
                "customer_id": (
                    customer["id"]
                ),
                "plan_id": plan["id"],
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            422,
        )

    def test_duplicate_active_subscription_blocked(
        self,
    ):
        plan = self.create_plan().json()

        customer = (
            self.create_customer().json()
        )

        payload = {
            "customer_id": customer["id"],
            "plan_id": plan["id"],
        }

        first_response = self.client.post(
            "/api/v1/subscriptions/",
            payload,
            format="json",
        )

        second_response = (
            self.client.post(
                "/api/v1/subscriptions/",
                payload,
                format="json",
            )
        )

        self.assertEqual(
            first_response.status_code,
            201,
        )

        self.assertEqual(
            second_response.status_code,
            409,
        )

    def test_invoice_uses_price_snapshot(
        self,
    ):
        plan = self.create_plan().json()

        customer = (
            self.create_customer().json()
        )

        subscription = (
            self.client.post(
                "/api/v1/subscriptions/",
                {
                    "customer_id": (
                        customer["id"]
                    ),
                    "plan_id": plan["id"],
                },
                format="json",
            ).json()
        )

        self.client.patch(
            (
                f"/api/v1/plans/"
                f"{plan['id']}/"
            ),
            {
                "price": "1500.00",
            },
            format="json",
        )

        invoice = self.client.post(
            (
                "/api/v1/invoices/"
                "generate/"
            ),
            {
                "subscription_id": (
                    subscription["id"]
                )
            },
            format="json",
        ).json()

        self.assertEqual(
            Decimal(
                invoice["amount_due"]
            ),
            Decimal("1000.00"),
        )

    def test_successful_payment_cannot_exceed_remaining(
        self,
    ):
        (
            _,
            _,
            _,
            invoice,
        ) = self.seed_invoice()

        response = self.client.post(
            (
                f"/api/v1/invoices/"
                f"{invoice['id']}/"
                f"payments/"
            ),
            {
                "amount": "1000.01",
                "currency": "INR",
                "status": "success",
                "provider_reference": (
                    "overpayment"
                ),
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            422,
        )

    def test_partial_and_full_payment_statuses(
        self,
    ):
        (
            _,
            _,
            _,
            invoice,
        ) = self.seed_invoice()

        partial_response = (
            self.client.post(
                (
                    f"/api/v1/invoices/"
                    f"{invoice['id']}/"
                    f"payments/"
                ),
                {
                    "amount": "400.00",
                    "currency": "INR",
                    "status": "success",
                    "provider_reference": (
                        "partial-payment"
                    ),
                },
                format="json",
            )
        )

        self.assertEqual(
            partial_response.status_code,
            201,
        )

        self.assertEqual(
            partial_response.json()[
                "invoice"
            ]["status"],
            "partially_paid",
        )

        final_response = (
            self.client.post(
                (
                    f"/api/v1/invoices/"
                    f"{invoice['id']}/"
                    f"payments/"
                ),
                {
                    "amount": "600.00",
                    "currency": "INR",
                    "status": "success",
                    "provider_reference": (
                        "final-payment"
                    ),
                },
                format="json",
            )
        )

        self.assertEqual(
            final_response.status_code,
            201,
        )

        self.assertEqual(
            final_response.json()[
                "invoice"
            ]["status"],
            "paid",
        )

    def test_failed_payment_does_not_change_amount_paid(
        self,
    ):
        (
            _,
            _,
            _,
            invoice,
        ) = self.seed_invoice()

        response = self.client.post(
            (
                f"/api/v1/invoices/"
                f"{invoice['id']}/"
                f"payments/"
            ),
            {
                "amount": "500.00",
                "currency": "INR",
                "status": "failed",
                "provider_reference": (
                    "failed-payment"
                ),
                "failure_reason": (
                    "Insufficient funds"
                ),
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            201,
        )

        invoice_data = response.json()[
            "invoice"
        ]

        self.assertEqual(
            Decimal(
                invoice_data[
                    "amount_paid"
                ]
            ),
            Decimal("0.00"),
        )

        self.assertEqual(
            invoice_data["status"],
            "issued",
        )

    def test_ledger_entries_are_traceable(
        self,
    ):
        (
            _,
            customer,
            _,
            invoice,
        ) = self.seed_invoice()

        self.client.post(
            (
                f"/api/v1/invoices/"
                f"{invoice['id']}/"
                f"payments/"
            ),
            {
                "amount": "100.00",
                "currency": "INR",
                "status": "success",
                "provider_reference": (
                    "trace-payment"
                ),
            },
            format="json",
        )

        response = self.client.get(
            (
                f"/api/v1/customers/"
                f"{customer['id']}/"
                f"ledger/"
            )
        )

        self.assertEqual(
            response.status_code,
            200,
        )

        self.assertEqual(
            len(response.json()),
            2,
        )

        self.assertEqual(
            response.json()[0][
                "event_type"
            ],
            "invoice_created",
        )

        self.assertEqual(
            response.json()[1][
                "reference_id"
            ],
            "payment:trace-payment",
        )