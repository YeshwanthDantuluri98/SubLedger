# SubLedger — Django REST Framework Billing Backend

SubLedger is a simplified SaaS billing backend built using Django REST Framework and PostgreSQL.

The project manages plans, customers, subscriptions, invoices, payment attempts, and ledger entries while maintaining a clean separation between routes, serializers, services, repositories, models, configuration, and database logic.

The implementation is designed to be easy to understand, test, extend, and submit as a Low-Level Design assignment.

---

## Features

* Create and manage SaaS plans
* Create customers with unique email addresses
* Create customer subscriptions
* Prevent subscriptions to inactive plans
* Prevent duplicate active subscriptions for the same customer and plan
* Store plan price snapshots in subscriptions
* Generate invoices from active subscriptions
* Record successful, partial, full, and failed payments
* Prevent successful overpayments
* Automatically update invoice payment status
* Create append-only ledger entries
* Maintain traceable ledger references
* PostgreSQL database support
* Docker and Docker Compose support
* Swagger and ReDoc API documentation
* Postman collection
* Automated business-rule tests

---

## Technology Stack

* Django 5
* Django REST Framework
* PostgreSQL 16
* psycopg 3
* Docker
* Docker Compose
* Gunicorn
* drf-spectacular
* Django APITestCase
* Postman

---

## Architecture

The application follows a layered architecture.

```text
HTTP Request
     |
     v
URL Configuration
     |
     v
APIView
     |
     v
Serializer
     |
     v
Service Layer
     |
     v
Repository Layer
     |
     v
Django ORM Models
     |
     v
PostgreSQL
```

### Layer responsibilities

| Layer        | Responsibility                                 |
| ------------ | ---------------------------------------------- |
| URLs         | Map endpoints to views                         |
| Views        | Handle HTTP requests and responses             |
| Serializers  | Validate request data and serialize responses  |
| Services     | Apply business rules and coordinate workflows  |
| Repositories | Handle database queries and persistence        |
| Models       | Define tables, relationships, and constraints  |
| Settings     | Configure Django, PostgreSQL, DRF, and Swagger |
| Tests        | Validate important business rules              |

---

## Project Structure

```text
subledger_django/
├── manage.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── entrypoint.sh
├── .env.example
├── .gitignore
├── Makefile
├── README.md
├── DESIGN.md
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── apps/
│   ├── __init__.py
│   └── billing/
│       ├── __init__.py
│       ├── apps.py
│       ├── admin.py
│       ├── choices.py
│       ├── exceptions.py
│       ├── models.py
│       ├── serializers.py
│       ├── views.py
│       ├── urls.py
│       │
│       ├── repositories/
│       │   ├── __init__.py
│       │   ├── plan_repository.py
│       │   ├── customer_repository.py
│       │   ├── subscription_repository.py
│       │   ├── invoice_repository.py
│       │   ├── payment_repository.py
│       │   └── ledger_repository.py
│       │
│       ├── services/
│       │   ├── __init__.py
│       │   ├── plan_service.py
│       │   ├── customer_service.py
│       │   ├── subscription_service.py
│       │   ├── invoice_service.py
│       │   ├── payment_service.py
│       │   └── ledger_service.py
│       │
│       ├── migrations/
│       │   ├── __init__.py
│       │   └── 0001_initial.py
│       │
│       └── tests/
│           ├── __init__.py
│           └── test_business_rules.py
│
└── postman/
    └── SubLedger_Django.postman_collection.json
```

---

## Domain Models

### Plan

Represents a SaaS billing plan.

Important fields:

* `name`
* `price`
* `currency`
* `billing_interval`
* `is_active`
* `created_at`

### Customer

Represents a customer using the SaaS product.

Important fields:

* `name`
* `email`
* `created_at`

The customer email must be unique.

### Subscription

Connects a customer to a plan.

Important fields:

* `customer`
* `plan`
* `status`
* `started_at`
* `cancelled_at`
* `plan_price_snapshot`
* `currency_snapshot`

The subscription stores a price snapshot so future plan-price changes do not change historical billing values.

### Invoice

Represents an amount due for a subscription.

Important fields:

* `subscription`
* `customer`
* `amount_due`
* `amount_paid`
* `currency`
* `status`
* `period_start`
* `period_end`
* `due_date`
* `created_at`

### PaymentAttempt

Stores every successful or failed payment attempt.

Important fields:

* `invoice`
* `amount`
* `currency`
* `status`
* `provider_reference`
* `failure_reason`
* `created_at`

### LedgerEntry

Stores append-only billing events.

Important fields:

* `customer`
* `invoice`
* `event_type`
* `amount`
* `currency`
* `reference_id`
* `description`
* `created_at`

Ledger entries cannot be modified or deleted after creation.

---

## Relationships

```text
Customer
 ├── has many Subscriptions
 ├── has many Invoices
 └── has many LedgerEntries

Plan
 └── has many Subscriptions

Subscription
 └── has many Invoices

Invoice
 ├── has many PaymentAttempts
 └── has many LedgerEntries
```

---

## Business Rules

The following rules are implemented:

1. Plan price must be greater than zero.
2. Customer email must be unique.
3. A subscription cannot be created for an inactive plan.
4. A customer cannot have two active subscriptions to the same plan.
5. Subscription stores the plan price and currency snapshot.
6. Invoice amount comes from the subscription price snapshot.
7. A successful payment cannot exceed the remaining invoice amount.
8. Partial payments move the invoice to `partially_paid`.
9. Full payments move the invoice to `paid`.
10. Failed payments do not increase `amount_paid`.
11. Failed payments require a failure reason.
12. Payment provider references must be unique.
13. Ledger entries are append-only.
14. Ledger entries are traceable through `reference_id`.
15. Invoice creation and ledger creation happen in one transaction.
16. Payment attempt, invoice update, and ledger creation happen in one transaction.
17. Payment processing uses row locking to reduce concurrent overpayment risk.

---

## SOLID Principles

### Single Responsibility Principle

Each class has one clear responsibility.

Examples:

* Serializer validates API input.
* Service applies business rules.
* Repository handles database operations.
* View handles HTTP request and response.

### Open/Closed Principle

The project can be extended with new features such as refunds, taxes, discounts, payment providers, or webhooks without rewriting the existing architecture.

### Liskov Substitution Principle

Repository and payment provider implementations can be replaced by alternate implementations if they follow the same expected behavior.

### Interface Segregation Principle

The application uses separate repositories for plans, customers, subscriptions, invoices, payments, and ledger entries instead of one large repository.

### Dependency Inversion Principle

Business services do not directly contain all ORM queries. They depend on repository classes for persistence behavior.

---

## Design Patterns

The following patterns are used:

* Layered Architecture
* Repository Pattern
* Service Layer Pattern
* Transaction Script Pattern
* Price Snapshot Pattern
* Append-Only Ledger Pattern
* Dependency Injection through service composition
* Database Row Locking using `select_for_update()`

---

## Prerequisites

Install the following:

* Docker Desktop
* Docker Compose
* Git
* Postman
* VS Code or PyCharm

Python and PostgreSQL do not need to be installed locally when running the application through Docker.

Verify Docker:

```bash
docker --version
docker compose version
```

---

## Environment Setup

Create a `.env` file from `.env.example`.

### Windows PowerShell

```powershell
Copy-Item .env.example .env
```

### Windows Command Prompt

```cmd
copy .env.example .env
```

### macOS or Linux

```bash
cp .env.example .env
```

Use the following values:

```env
DJANGO_SECRET_KEY=change-me-in-production
DJANGO_DEBUG=true
DJANGO_ALLOWED_HOSTS=*

POSTGRES_DB=subledger
POSTGRES_USER=subledger
POSTGRES_PASSWORD=subledger
POSTGRES_HOST=db
POSTGRES_PORT=5432
```

Inside Docker, PostgreSQL must use the host:

```text
db
```

This is the PostgreSQL service name in `docker-compose.yml`.

---

## Run the Project with Docker

Build and start the application:

```bash
docker compose up --build
```

Run in the background:

```bash
docker compose up --build -d
```

Check running containers:

```bash
docker compose ps
```

Expected services:

```text
subledger-django
subledger-postgres
```

The entrypoint automatically:

1. Waits for PostgreSQL.
2. Runs Django migrations.
3. Starts Gunicorn.
4. Exposes the application on port 8000.

---

## Application URLs

### Health API

```text
http://localhost:8000/api/v1/health/
```

Expected response:

```json
{
  "status": "ok",
  "service": "SubLedger"
}
```

### Swagger UI

```text
http://localhost:8000/api/docs/
```

### ReDoc

```text
http://localhost:8000/api/redoc/
```

### OpenAPI Schema

```text
http://localhost:8000/api/schema/
```

### Django Admin

```text
http://localhost:8000/admin/
```

---

## Database Configuration

Django reads PostgreSQL credentials from environment variables.

```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("POSTGRES_DB", "subledger"),
        "USER": os.getenv("POSTGRES_USER", "subledger"),
        "PASSWORD": os.getenv("POSTGRES_PASSWORD", "subledger"),
        "HOST": os.getenv("POSTGRES_HOST", "db"),
        "PORT": os.getenv("POSTGRES_PORT", "5432"),
    }
}
```

Docker services communicate through the internal Docker network.

```text
Django web container → db:5432
```

---

## Database Migrations

Run migrations:

```bash
docker compose exec web python manage.py migrate
```

View migration status:

```bash
docker compose exec web python manage.py showmigrations
```

After changing models:

```bash
docker compose exec web python manage.py makemigrations billing
docker compose exec web python manage.py migrate
```

---

## Create Django Superuser

```bash
docker compose exec web python manage.py createsuperuser
```

Enter username, email, and password.

Then log in at:

```text
http://localhost:8000/admin/
```

---

## API Endpoints

| Method | Endpoint                             | Description          |
| ------ | ------------------------------------ | -------------------- |
| GET    | `/api/v1/health/`                    | Health check         |
| POST   | `/api/v1/plans/`                     | Create plan          |
| GET    | `/api/v1/plans/`                     | List plans           |
| PATCH  | `/api/v1/plans/{id}/`                | Update plan          |
| POST   | `/api/v1/customers/`                 | Create customer      |
| GET    | `/api/v1/customers/`                 | List customers       |
| POST   | `/api/v1/subscriptions/`             | Create subscription  |
| GET    | `/api/v1/subscriptions/`             | List subscriptions   |
| POST   | `/api/v1/subscriptions/{id}/cancel/` | Cancel subscription  |
| POST   | `/api/v1/invoices/generate/`         | Generate invoice     |
| GET    | `/api/v1/invoices/`                  | List invoices        |
| GET    | `/api/v1/invoices/{id}/`             | Retrieve invoice     |
| POST   | `/api/v1/invoices/{id}/payments/`    | Record payment       |
| GET    | `/api/v1/customers/{id}/ledger/`     | View customer ledger |

---

## API Testing Flow

### 1. Create Plan

```http
POST /api/v1/plans/
```

```json
{
  "name": "Growth",
  "price": "1000.00",
  "currency": "INR",
  "billing_interval": "monthly",
  "is_active": true
}
```

### 2. Create Customer

```http
POST /api/v1/customers/
```

```json
{
  "name": "Nitish",
  "email": "nitish@example.com"
}
```

### 3. Create Subscription

```http
POST /api/v1/subscriptions/
```

```json
{
  "customer_id": 1,
  "plan_id": 1
}
```

### 4. Generate Invoice

```http
POST /api/v1/invoices/generate/
```

```json
{
  "subscription_id": 1
}
```

Example response:

```json
{
  "id": 1,
  "subscription_id": 1,
  "customer_id": 1,
  "amount_due": "1000.00",
  "amount_paid": "0.00",
  "currency": "INR",
  "status": "issued"
}
```

### 5. Record Partial Payment

```http
POST /api/v1/invoices/1/payments/
```

```json
{
  "amount": "400.00",
  "currency": "INR",
  "status": "success",
  "provider_reference": "PAYMENT-1001"
}
```

Expected invoice status:

```text
partially_paid
```

### 6. Record Final Payment

```http
POST /api/v1/invoices/1/payments/
```

```json
{
  "amount": "600.00",
  "currency": "INR",
  "status": "success",
  "provider_reference": "PAYMENT-1002"
}
```

Expected invoice status:

```text
paid
```

### 7. Record Failed Payment

```http
POST /api/v1/invoices/1/payments/
```

```json
{
  "amount": "500.00",
  "currency": "INR",
  "status": "failed",
  "provider_reference": "PAYMENT-FAILED-1001",
  "failure_reason": "Insufficient funds"
}
```

A failed payment does not change the invoice amount paid.

### 8. View Customer Ledger

```http
GET /api/v1/customers/1/ledger/
```

Example response:

```json
[
  {
    "event_type": "invoice_created",
    "amount": "1000.00",
    "currency": "INR",
    "reference_id": "invoice:1:created"
  },
  {
    "event_type": "payment_success",
    "amount": "400.00",
    "currency": "INR",
    "reference_id": "payment:PAYMENT-1001"
  }
]
```

---

## Automated Tests

Run all tests:

```bash
docker compose exec web python manage.py test
```

Run only billing tests:

```bash
docker compose exec web python manage.py test apps.billing.tests
```

Run with detailed output:

```bash
docker compose exec web python manage.py test apps.billing.tests --verbosity=2
```

The test suite covers:

* Plan price validation
* Unique customer email
* Inactive plan restriction
* Duplicate active subscription restriction
* Price snapshot behavior
* Successful payment overpayment restriction
* Partial payment status
* Full payment status
* Failed payment behavior
* Ledger traceability

Django creates a temporary PostgreSQL test database and removes it after testing.

---

## Postman Testing

Import:

```text
postman/SubLedger_Django.postman_collection.json
```

Run requests in this order:

1. Health
2. Create Plan
3. Create Customer
4. Create Subscription
5. Generate Invoice
6. Partial Payment
7. Final Payment
8. Customer Ledger

The collection stores these values automatically:

```text
planId
customerId
subscriptionId
invoiceId
```

---

## Access PostgreSQL

Open PostgreSQL shell:

```bash
docker compose exec db psql -U subledger -d subledger
```

List tables:

```sql
\dt
```

View plans:

```sql
SELECT * FROM billing_plan;
```

View customers:

```sql
SELECT * FROM billing_customer;
```

View subscriptions:

```sql
SELECT * FROM billing_subscription;
```

View invoices:

```sql
SELECT
    id,
    customer_id,
    subscription_id,
    amount_due,
    amount_paid,
    currency,
    status
FROM billing_invoice;
```

View payment attempts:

```sql
SELECT
    id,
    invoice_id,
    amount,
    currency,
    status,
    provider_reference,
    failure_reason
FROM billing_paymentattempt;
```

View ledger entries:

```sql
SELECT
    id,
    customer_id,
    invoice_id,
    event_type,
    amount,
    currency,
    reference_id
FROM billing_ledgerentry;
```

Exit:

```sql
\q
```

---

## Useful Docker Commands

Start containers:

```bash
docker compose up --build
```

Start in background:

```bash
docker compose up --build -d
```

Check containers:

```bash
docker compose ps
```

View Django logs:

```bash
docker compose logs -f web
```

View PostgreSQL logs:

```bash
docker compose logs -f db
```

Restart Django:

```bash
docker compose restart web
```

Stop containers:

```bash
docker compose down
```

Stop containers and delete database volume:

```bash
docker compose down -v
```

Use `-v` carefully because it permanently deletes PostgreSQL data.

Rebuild without cache:

```bash
docker compose build --no-cache
docker compose up
```

Open Django shell:

```bash
docker compose exec web python manage.py shell
```

Run Django checks:

```bash
docker compose exec web python manage.py check
```

---

## PostgreSQL Port Conflict

If port `5432` is already being used, remove the PostgreSQL `ports` section from `docker-compose.yml`.

Django will still connect internally through:

```text
db:5432
```

Alternatively, expose PostgreSQL on port `5433`:

```yaml
ports:
  - "5433:5432"
```

Keep the internal Django configuration as:

```env
POSTGRES_HOST=db
POSTGRES_PORT=5432
```

External database tools should then use:

```text
Host: localhost
Port: 5433
```

---

## Local Setup Without Docker

Docker is recommended, but the application can also run locally.

Create virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start only PostgreSQL through Docker:

```bash
docker compose up -d db
```

Change:

```env
POSTGRES_HOST=localhost
```

Run migrations:

```bash
python manage.py migrate
```

Start Django:

```bash
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/api/docs/
```

---

## Assumptions

* One invoice uses one currency.
* Payment currency must match invoice currency.
* Monthly billing uses a 30-day period.
* Yearly billing uses a 365-day period.
* Subscription price snapshot is used for invoice generation.
* Payment provider references are globally unique.
* Failed payments require a failure reason.
* Ledger entries are event-style entries rather than double-entry accounting journals.
* Authentication and authorization are outside the base assignment scope.

---

## Limitations

The following are intentionally outside the current scope:

* Real payment gateway integration
* Authentication and role-based authorization
* Refunds
* Tax calculation
* Discounts and coupons
* Payment webhooks
* Recurring background invoice generation
* Email notifications
* PDF invoice generation
* Multi-currency conversion
* Double-entry accounting
* Alembic-style migration tooling
* Production-grade monitoring

---

## Production Improvements

For a production version, consider adding:

* JWT authentication
* User permissions
* Payment gateway integration
* Idempotency keys
* Celery for recurring invoices
* Redis
* Webhook handling
* Refund support
* Tax calculation
* Invoice PDF generation
* Audit logging
* Structured application logging
* Rate limiting
* Monitoring and alerting
* CI/CD pipeline
* PostgreSQL backups
* Secrets management
* Separate development and production settings
* Nginx reverse proxy
* HTTPS

---

## Final Verification

Run a clean setup:

```bash
docker compose down -v
docker compose up --build -d
```

Check containers:

```bash
docker compose ps
```

Run Django checks:

```bash
docker compose exec web python manage.py check
```

Run migrations:

```bash
docker compose exec web python manage.py migrate
```

Run tests:

```bash
docker compose exec web python manage.py test --verbosity=2
```

Verify Swagger:

```text
http://localhost:8000/api/docs/
```

Run the Postman collection.

---

## GitHub Submission

Initialize Git:

```bash
git init
git add .
git commit -m "Complete SubLedger Django DRF backend"
git branch -M main
git remote add origin <YOUR_GITHUB_REPOSITORY_URL>
git push -u origin main
```

Do not commit `.env`.

Commit `.env.example` so the required environment variables are documented.

The final submission should include:

* Complete Django source code
* PostgreSQL configuration
* Dockerfile
* Docker Compose
* README.md
* DESIGN.md
* Migration files
* Automated tests
* Postman collection
* Swagger screenshot
* Test-result screenshot
* Postman Runner screenshot
