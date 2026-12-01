# Delight

Delight is a Django storefront for browsing food products, creating an account, and managing a session-based shopping cart. It also includes customer profile pages and an optional AI chatbot.

## Current features

- Product catalogue and product detail pages
- Read-only JSON API for listing, searching, and viewing products
- Product descriptions and a reusable command for adding five sample catalogue products
- About and Contact pages with a validated contact form
- Product sale pricing and uploaded product images/videos
- Registration, email OTP login, and profile management
- Session-based cart with quantity updates and removal
- Checkout that saves delivery details and order line items
- Customer order history and admin order status management
- Django admin for products, profiles, and users
- Optional OpenAI chatbot endpoint

## Screenshots

### Storefront

![Delight storefront homepage](screenshots/home.png)

### Product details

![Product detail page](screenshots/product-detail.png)

### Cart and store pages

![Empty cart page](screenshots/cart.png)

![About page](screenshots/about.png)

![Contact page](screenshots/contact.png)

## Run locally

Requirements: Python 3.12 or newer. The project uses the Django 5.2 long-term support series.

Install Python 3.12 or newer first and make sure the `py` launcher works. Then, in Windows PowerShell from this project folder:

1. Create a virtual environment with `py -m venv .venv`.
2. Activate it with `.\.venv\Scripts\Activate.ps1`.
3. Install dependencies with `python -m pip install -r requirements.txt`.
4. Create the database tables with `python manage.py migrate`.
5. Add the sample product descriptions and listings with `python manage.py seed_demo_products`.
6. Create an admin account with `python manage.py createsuperuser`.
7. Start the site with `python manage.py runserver` and open `http://127.0.0.1:8000/`.
8. Manage products at `http://127.0.0.1:8000/admin/`.

## Product API

The public, read-only product API returns JSON and supports a simple text search:

- `GET /api/products/` — list products
- `GET /api/products/?q=petha` — search product names and descriptions
- `GET /api/products/1/` — view one product by ID

The list response includes a `count` and a `results` array. Each product contains its ID, name, description, price, sale information, and image URL. Product prices are returned as strings to preserve decimal precision. Unsupported methods return `405`, and an unknown product ID returns `404`.

## Verify changes

Run `python manage.py check`, `python manage.py makemigrations --check --dry-run`, and `python manage.py test` after installing dependencies.

The automated tests cover checkout and order ownership, OTP verification limits, and product API listing, search, detail, and unsupported methods.

The default email backend writes login OTP and contact form messages to the runserver console, so local use does not need SMTP credentials. For real SMTP, set `DJANGO_EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend` and configure the `EMAIL_*` environment variables. Set `CONTACT_EMAIL` to the inbox that should receive contact messages. Set `OPENAI_API_KEY` to enable the chatbot.

## Important before publishing

- The database and uploaded media are local data and are excluded from Git. Add products and media in your own development database.
- Use a new, private `DJANGO_SECRET_KEY` and set `DJANGO_DEBUG=false` for deployment.
- Revoke any email or AI credentials that were previously stored in project files, then configure replacements outside the repository.
- Checkout records an order but does not process payments or calculate shipping/tax.
- Sample catalogue products use demo prices and should be reviewed before real sales.

## Project layout

- `food/`: product catalogue, user accounts, profile, and templates
- `cart/`: session cart implementation and pages
- `chatbot/`: optional assistant endpoint
- `delight/`: Django settings and root URL configuration
