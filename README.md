# Django Ecommerce

<p>
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python 3.12">
  <img src="https://img.shields.io/badge/Django-5.2%2B-092E20?logo=django&logoColor=white" alt="Django 5.2 or newer">
  <img src="https://img.shields.io/badge/Payments-Stripe-635BFF?logo=stripe&logoColor=white" alt="Stripe payments">
  <img src="https://img.shields.io/badge/Hosting-Vercel-000000?logo=vercel&logoColor=white" alt="Hosted on Vercel">
  <img src="https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white" alt="SQLite database">
</p>

A small Django storefront project built under NexVerix. It includes product browsing, category pages, a cart, user accounts and a Stripe Checkout flow. The storefront is currently populated with sample products, so it is ready for development and testing rather than a finished shop with a real inventory.

**Live site:** https://django-ecommerce-jbznahegb-nexverix1.vercel.app  
**Repository:** https://github.com/NexVerix/django-ecommerce

## Screenshots

A few screens from the current storefront:

<table>
  <tr>
    <td width="50%">
      <img src="screenshots/Home_page.png" alt="Storefront home page" width="100%">
      <p align="center"><sub>Storefront</sub></p>
    </td>
    <td width="50%">
      <img src="screenshots/Cart.png" alt="Shopping cart" width="100%">
      <p align="center"><sub>Shopping cart</sub></p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="screenshots/Login.png" alt="Login page" width="100%">
      <p align="center"><sub>Login</sub></p>
    </td>
    <td width="50%">
      <img src="screenshots/SIgnup.png" alt="Sign up page" width="100%">
      <p align="center"><sub>Sign up</sub></p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="screenshots/Order_History.png" alt="Order history page" width="100%">
      <p align="center"><sub>Order history</sub></p>
    </td>
    <td width="50%">
      <img src="screenshots/Payment_Page.png" alt="Stripe checkout page" width="100%">
      <p align="center"><sub>Checkout</sub></p>
    </td>
  </tr>
</table>

## What it includes

- Sign up, log in and log out
- Browse the storefront and view individual product pages
- Browse products by category, search and sort listings
- Add products to a cart, change quantities and remove items
- Start a Stripe Checkout session
- View order history
- Use the Django admin and a separate store dashboard to manage site data

## Built with

- Python 3.12
- Django
- SQLite
- Stripe
- Gunicorn
- WhiteNoise for static files

## Run it locally

You’ll need Python 3.12 and pip.

1. Clone the repository and enter the project directory:

   ```bash
   git clone https://github.com/NexVerix/django-ecommerce.git
   cd django-ecommerce
   ```

2. Create and activate a virtual environment.

   **Windows (PowerShell):**

   ```powershell
   py -3.12 -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   **macOS / Linux:**

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy `.env.example` to a new file named `.env`, then set the values for your environment. At minimum, use a long, random `DJANGO_SECRET_KEY` and keep `DJANGO_DEBUG=true` for local development. The app reads environment variables directly; if you use a local `.env` file, load it in your shell or through your preferred environment-variable tool before starting Django.

   Stripe keys are only needed to test checkout. Use Stripe test keys while developing.

5. Create the database tables and start the development server:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

   Open http://127.0.0.1:8000 in your browser.

To create an administrator account for the Django admin, run:

```bash
python manage.py createsuperuser
```

## Configuration

The example environment file lists the settings used by the project:

| Variable | Purpose |
| --- | --- |
| `DJANGO_SECRET_KEY` | Django secret key. Set a private, randomly generated value. |
| `DJANGO_DEBUG` | Enables or disables debug mode. Keep it off in production. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names Django may serve. |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Comma-separated trusted HTTPS origins, including the scheme. |
| `DJANGO_SECURE_SSL_REDIRECT` | Whether Django should redirect HTTP requests to HTTPS. |
| `STRIPE_SECRET_KEY` | Stripe secret key. Never expose this in browser code or commit it. |
| `STRIPE_PUBLISHABLE_KEY` | Stripe publishable key used by the checkout flow. |

Do not commit your real `.env` file or live API keys. The repository includes `.env.example` as a starting point.

## Main pages

| Page | Path |
| --- | --- |
| Storefront | `/` |
| All categories | `/categories/` |
| Category listing | `/category/<slug>/` |
| Product details | `/product/<id>/` |
| Cart | `/cart/` |
| Checkout | `/checkout/` |
| Orders | `/orders/` |
| Sign up | `/signup/` |
| Log in | `/login/` |
| Django admin | `/admin/` |
| Store dashboard | `/admin-dashboard/` |

## Deployment and database notes

The project is connected to Vercel and deploys from the `main` branch. Set the production environment variables in the Vercel project settings; do not put secrets in the repository.

The current Django settings use SQLite. That is convenient for local development, but it is not a suitable persistent database for a serverless production deployment: local database files may not persist between executions or deployments. Treat production data as temporary until a persistent database is configured. A move to Supabase or MongoDB can be planned separately; the application currently uses Django's SQLite configuration.

Stripe should remain in test mode until the payment flow, webhook handling and order records have been properly checked for production use.

## Project layout

```text
.
├── dashboard/       # Store dashboard views and URLs
├── ecommerce/       # Django project settings and root URLs
├── screenshots/     # Interface screenshots
├── static/          # CSS and other static assets
├── store/           # Storefront, cart, products and orders
├── manage.py
├── requirements.txt
└── runtime.txt
```

## Contributing

If you spot a bug or have an improvement in mind, open an issue or send a pull request. For larger changes, it’s worth discussing the approach first.

## License

There is no license file in the repository at the moment. Add one if you intend to distribute the project under specific terms.
