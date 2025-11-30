#  Aforro E-Commerce Backend

A production-ready backend service for a simplified e-commerce platform
built using **Django** and **Django REST Framework**.\
Includes complete order workflows, inventory management,
search/autocomplete, async tasks with Celery, and full Dockerized
deployment.

------------------------------------------------------------------------

##  Features

-   **Order Management**
    -   Transactional order creation with inventory locks
    -   Store-wise order listing (newest first, optimized, no N+1)
-   **Inventory**
    -   Store inventory listing (alphabetical product order)
    -   Per-store inventory quantity annotations
-   **Search**
    -   Product search with filters, sorting, pagination
    -   Product autocomplete with **Redis caching + rate limiting**
-   **Async Processing**
    -   Asynchronous email sending using **Celery worker**
    -   Scheduled jobs via **Celery beat**
-   **Developer Tools**
    -   `seed` command to generate demo data
    -   Basic automated tests covering core flows

------------------------------------------------------------------------

##  Tech Stack

  Layer                    Technology
  ------------------------ -------------------------------
  Backend                  Django, Django REST Framework
  Database                 PostgreSQL
  Cache / Message Broker   Redis
  Async Tasks              Celery worker + Celery beat
  Deployment               Docker & Docker Compose

------------------------------------------------------------------------

##  Local Development (Without Docker)

### 1. Create and activate virtual environment

``` bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Set Django, DB, Redis, and Email settings such as:

-   SECRET_KEY
-   DEBUG
-   POSTGRES
-   REDIS_URL
-   EMAIL

You may use a `.env` file.

### 3. Run Migrations & Seed Data

``` bash
python manage.py migrate
python manage.py seed
```

### 4. Start the Development Server

``` bash
python manage.py runserver
```

### 5. Run Celery Worker

``` bash
celery -A aforro_ecom worker -l info
```

### 6. Run Celery Beat

``` bash
celery -A aforro_ecom beat -l info
```

> Ensure **PostgreSQL** and **Redis** are running locally.

------------------------------------------------------------------------

##  Docker Setup

### Build & Start

``` bash
docker compose up --build
# Or
docker compose up
```

### Services

-   django -- API server (Gunicorn)
-   postgres -- PostgreSQL
-   redis -- Redis (cache + Celery broker)
-   celery-worker -- Celery worker
-   celery-beat -- Celery beat

------------------------------------------------------------------------

## Run Migrations & Seed inside Docker

``` bash
docker compose run --rm django python manage.py migrate
docker compose run --rm django python manage.py seed_data
```

------------------------------------------------------------------------

## Running Tests

### Locally

``` bash
python manage.py test
```

### Docker

``` bash
docker compose run --rm django python manage.py test
```

------------------------------------------------------------------------

## Celery Configuration

-   Defined in `core/celery.py`
-   Loaded via `celery_app` in `core/__init__.py`
-   Uses Redis as broker + result backend

### Main Tasks

-   `send_order_confirmation_email(order_id)`
-   Periodic tasks via Celery beat

------------------------------------------------------------------------

## Test Coverage

###  Orders

-   Confirms orders when stock is sufficient\
-   Rejects orders when stock is insufficient\
-   Inventory stays unchanged on failure

###  Product Search

-   Keyword + store filtering\
-   Correct inventory_quantity annotation

###  Inventory

-   Alphabetical product listing per store

------------------------------------------------------------------------

##  Deployment Notes

-   Use a Gmail App Password (or similar SMTP provider)
-   Set `DEBUG=False` & update `ALLOWED_HOSTS`
-   Project demonstrates:
    -   Clean REST APIs\
    -   Transactional business logic\
    -   Celery + Redis integration\
    -   Dockerized architecture\
    -   Automated testing