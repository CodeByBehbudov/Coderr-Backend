# Coderr Backend

Coderr Backend is a REST API for a service marketplace. Customers can find business offers, place orders and submit reviews. Business users can create offers and manage assigned orders.

The project was developed with Django and Django REST Framework.

## Features

- User registration and token-based login
- Customer and business user types
- Automatic profile creation
- Profile details and image uploads
- Business and customer profile lists
- Offer creation with Basic, Standard and Premium packages
- Offer search, filtering, ordering and pagination
- Order creation and status management
- Active and completed order statistics
- Customer reviews and ratings
- Marketplace statistics through a public base-info endpoint
- Role-based permissions
- Django admin configuration
- Automated API, serializer and model tests

## Technologies

- Python
- Django
- Django REST Framework
- SQLite
- Token Authentication
- Pillow
- django-filter
- python-dotenv
- Coverage.py

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd Coderr-Backend
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` and create a local `.env` file.

```bash
copy .env.example .env
```

Adjust the values in `.env` if necessary.

### 5. Apply migrations

```bash
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

The API is then available at:

```text
http://127.0.0.1:8000/api/
```

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/registration/` | Register a new user |
| POST | `/api/login/` | Log in and receive an authentication token |

### Profiles

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/profile/<user_id>/` | Retrieve a profile |
| PATCH | `/api/profile/<user_id>/` | Update the authenticated user's profile |
| GET | `/api/profiles/business/` | List business profiles |
| GET | `/api/profiles/customer/` | List customer profiles |

### Offers

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/offers/` | List and filter offers |
| POST | `/api/offers/` | Create an offer as a business user |
| GET | `/api/offers/<id>/` | Retrieve an offer |
| PATCH | `/api/offers/<id>/` | Update an owned offer |
| DELETE | `/api/offers/<id>/` | Delete an owned offer |
| GET | `/api/offerdetails/<id>/` | Retrieve an offer package |

The offer list supports search, filtering, ordering and pagination. Each page contains six offers.

### Orders

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/orders/` | List the authenticated user's orders |
| POST | `/api/orders/` | Create an order as a customer |
| PATCH | `/api/orders/<id>/` | Update an order status |
| DELETE | `/api/orders/<id>/` | Delete an order as a staff user |
| GET | `/api/order-count/<business_user_id>/` | Return active order count |
| GET | `/api/completed-order-count/<business_user_id>/` | Return completed order count |

### Reviews

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/reviews/` | List and filter reviews |
| POST | `/api/reviews/` | Create a review as a customer |
| PATCH | `/api/reviews/<id>/` | Update an owned review |
| DELETE | `/api/reviews/<id>/` | Delete an owned review |

A customer can review the same business only once. Ratings must be between 1 and 5.

### Marketplace Information

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/base-info/` | Return public marketplace statistics |

The response contains:

- `review_count`
- `average_rating`
- `business_profile_count`
- `offer_count`

## Authentication

Protected endpoints use token authentication.

Example request header:

```text
Authorization: Token <your-token>
```

## Tests

Run all automated tests:

```bash
python manage.py test
```

Current result:

```text
108 tests passed
```

## Test Coverage

Run the tests with coverage:

```bash
python -m coverage erase
python -m coverage run --source=auth_app,profiles_app,offers_app,orders_app,reviews_app,base_info_app,core manage.py test
python -m coverage report -m
```

Current total coverage:

```text
98%
```

## Migration Check

Check whether model changes require additional migrations:

```bash
python manage.py makemigrations --check --dry-run
```

Expected result:

```text
No changes detected
```

## Project Structure

```text
Coderr-Backend/
├── auth_app/
├── base_info_app/
├── core/
├── offers_app/
├── orders_app/
├── profiles_app/
├── reviews_app/
├── manage.py
├── requirements.txt
├── .env.example
└── README.md
```

## Development Status

The backend implementation is complete.

- 108 automated tests passing
- 98% test coverage
- No missing migrations
- Django system check passing

The frontend is provided separately by Developer Akademie and is not included in this repository.