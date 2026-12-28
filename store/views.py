from decimal import Decimal, InvalidOperation
import logging

import requests
import stripe
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.text import slugify
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from .models import Cart, CartItem, Order, OrderItem, Product

logger = logging.getLogger(__name__)
stripe.api_key = settings.STRIPE_SECRET_KEY
FAKE_STORE_API = "https://fakestoreapi.com"


# A built-in starter catalogue keeps the storefront available even when external
# product APIs are blocked. Replace or extend these entries through the admin later.
PRODUCT_CATALOG = [
    {"id": 1, "title": "Everyday Minimal Sneakers", "price": 54.00, "category": "Footwear", "image": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=900&q=85"},
    {"id": 2, "title": "Classic Leather Backpack", "price": 79.00, "category": "Accessories", "image": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=900&q=85"},
    {"id": 3, "title": "Studio Wireless Headphones", "price": 89.00, "category": "Electronics", "image": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=900&q=85"},
    {"id": 4, "title": "Modern Ceramic Table Lamp", "price": 42.00, "category": "Home", "image": "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=900&q=85"},
    {"id": 5, "title": "Everyday Cotton Tote", "price": 24.00, "category": "Accessories", "image": "https://images.unsplash.com/photo-1590874103328-eac38a683ce7?w=900&q=85"},
    {"id": 6, "title": "Essential Analog Watch", "price": 115.00, "category": "Accessories", "image": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=900&q=85"},
    {"id": 7, "title": "Soft Knit Throw Blanket", "price": 48.00, "category": "Home", "image": "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?w=900&q=85"},
    {"id": 8, "title": "Performance Water Bottle", "price": 19.00, "category": "Lifestyle", "image": "https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=900&q=85"},
    {"id": 9, "title": "Everyday Running Shoes", "price": 68.00, "category": "Footwear", "image": "https://images.unsplash.com/photo-1552346154-21d32810aba3?w=900&q=85"},
    {"id": 10, "title": "Minimal Desk Organizer", "price": 29.00, "category": "Home", "image": "https://images.unsplash.com/photo-1494438639946-1ebd1d20bf85?w=900&q=85"},
    {"id": 11, "title": "Compact Digital Camera", "price": 249.00, "category": "Electronics", "image": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=900&q=85"},
    {"id": 12, "title": "Polarized Everyday Sunglasses", "price": 39.00, "category": "Accessories", "image": "https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=900&q=85"},
]


def fetch_products():
    """Return the built-in catalogue; no third-party API is required."""
    return [product.copy() for product in PRODUCT_CATALOG]


@require_GET
def home(request):
    products = fetch_products()
    query = request.GET.get("q", "").strip().lower()
    category = request.GET.get("category", "").strip()
    categories = sorted({p.get("category", "") for p in products if p.get("category")})

    if query:
        products = [p for p in products if query in p.get("title", "").lower()]
    if category:
        products = [p for p in products if p.get("category") == category]

    try:
        min_price = Decimal(request.GET["min"]) if request.GET.get("min") else None
        max_price = Decimal(request.GET["max"]) if request.GET.get("max") else None
        if min_price is not None and min_price < 0 or max_price is not None and max_price < 0:
            raise InvalidOperation
    except InvalidOperation:
        messages.error(request, "Enter valid non-negative price filters.")
        min_price = max_price = None

    if min_price is not None:
        products = [p for p in products if Decimal(str(p.get("price", 0))) >= min_price]
    if max_price is not None:
        products = [p for p in products if Decimal(str(p.get("price", 0))) <= max_price]

    return render(request, "store/home.html", {"products": products, "categories": categories})



@require_GET
def categories_view(request):
    products = fetch_products()
    categories = []
    for name in sorted({p["category"] for p in products}):
        items = [p for p in products if p["category"] == name]
        categories.append({"name": name, "slug": slugify(name), "count": len(items), "image": items[0]["image"]})
    return render(request, "store/categories.html", {"categories": categories})


@require_GET
def category_detail(request, category_slug):
    products = fetch_products()
    category_name = next((p["category"] for p in products if slugify(p["category"]) == category_slug), None)
    if category_name is None:
        from django.http import Http404
        raise Http404("Category not found")
    matching = [p for p in products if p["category"] == category_name]
    query = request.GET.get("q", "").strip().lower()
    sort = request.GET.get("sort", "featured")
    if query:
        matching = [p for p in matching if query in p["title"].lower()]
    if sort == "price-low":
        matching.sort(key=lambda p: p["price"])
    elif sort == "price-high":
        matching.sort(key=lambda p: p["price"], reverse=True)
    elif sort == "name":
        matching.sort(key=lambda p: p["title"].lower())
    return render(request, "store/category.html", {
        "category": category_name, "category_slug": category_slug,
        "products": matching, "query": request.GET.get("q", ""), "sort": sort,
    })


@require_GET
def product_detail(request, product_id):
    product = next((p for p in PRODUCT_CATALOG if p["id"] == product_id), None)
    if product is None:
        from django.http import Http404
        raise Http404("Product not found")
    related = [p for p in PRODUCT_CATALOG if p["category"] == product["category"] and p["id"] != product_id][:4]
    return render(request, "store/product_detail.html", {"product": product, "related_products": related})


def signup_view(request):
    from django.contrib.auth.forms import UserCreationForm

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = UserCreationForm()
    return render(request, "store/signup.html", {"form": form})


def login_view(request):
    from django.contrib.auth.forms import AuthenticationForm

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            return redirect("home")
    else:
        form = AuthenticationForm(request)
    return render(request, "store/login.html", {"form": form})


@require_POST
@login_required(login_url="/login/")
def logout_view(request):
    logout(request)
    return redirect("home")


@require_POST
@login_required(login_url="/login/")
def add_to_cart(request, product_id):
    data = next((p for p in PRODUCT_CATALOG if p["id"] == product_id), None)
    if data is None:
        messages.error(request, "That product is currently unavailable.")
        return redirect("home")

    product, _ = Product.objects.get_or_create(
        title=data["title"],
        defaults={
            "price": Decimal(str(data["price"])),
            "image": data["image"],
            "category": data["category"],
        },
    )
    cart, _ = Cart.objects.get_or_create(user=request.user)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        item.quantity += 1
        item.save(update_fields=["quantity"])
    return redirect("cart")

@login_required(login_url="/login/")
def cart_view(request):
    cart, _ = Cart.objects.get_or_create(user=request.user)
    items = CartItem.objects.filter(cart=cart).select_related("product")
    total = sum((item.product.price * item.quantity for item in items), Decimal("0.00"))
    return render(request, "store/cart.html", {
        "items": items, "total": total, "stripe_public_key": settings.STRIPE_PUBLIC_KEY,
    })


@require_POST
@login_required(login_url="/login/")
def update_quantity(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    try:
        quantity = int(request.POST.get("quantity", ""))
    except (TypeError, ValueError):
        return HttpResponseBadRequest("Invalid quantity.")
    if not 1 <= quantity <= 99:
        return HttpResponseBadRequest("Quantity must be between 1 and 99.")
    item.quantity = quantity
    item.save(update_fields=["quantity"])
    return redirect("cart")


@require_POST
@login_required(login_url="/login/")
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.delete()
    return redirect("cart")


@require_POST
@login_required(login_url="/login/")
def create_checkout_session(request):
    if not settings.STRIPE_SECRET_KEY or not settings.STRIPE_PUBLIC_KEY:
        return HttpResponseBadRequest("Payments are not configured. Please contact the store administrator.")

    cart = get_object_or_404(Cart, user=request.user)
    items = list(CartItem.objects.filter(cart=cart).select_related("product"))
    if not items:
        return HttpResponseBadRequest("Your cart is empty.")

    line_items = [{
        "price_data": {
            "currency": "usd",
            "product_data": {"name": item.product.title},
            "unit_amount": int(item.product.price * 100),
        },
        "quantity": item.quantity,
    } for item in items]

    base_url = request.build_absolute_uri("/").rstrip("/")
    try:
        session = stripe.checkout.Session.create(
            mode="payment",
            line_items=line_items,
            client_reference_id=str(request.user.pk),
            metadata={"user_id": str(request.user.pk)},
            success_url=f"{base_url}{reverse('success')}?session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url=f"{base_url}{reverse('cart')}",
        )
    except stripe.error.StripeError:
        logger.exception("Stripe checkout session creation failed")
        return HttpResponseBadRequest("Unable to start checkout right now. Please try again.")

    from django.http import JsonResponse
    return JsonResponse({"url": session.url})


@login_required(login_url="/login/")
def success(request):
    session_id = request.GET.get("session_id")
    if not session_id or not settings.STRIPE_SECRET_KEY:
        return redirect("cart")

    try:
        session = stripe.checkout.Session.retrieve(session_id)
    except stripe.error.StripeError:
        logger.exception("Could not verify Stripe checkout session")
        messages.error(request, "We could not verify your payment. Please contact support if you were charged.")
        return redirect("cart")

    if str(session.get("client_reference_id")) != str(request.user.pk):
        return HttpResponseBadRequest("This payment session does not belong to your account.")
    if session.get("payment_status") != "paid":
        messages.warning(request, "Payment has not been confirmed yet.")
        return redirect("cart")

    cart = get_object_or_404(Cart, user=request.user)
    items = list(CartItem.objects.filter(cart=cart).select_related("product"))
    if not items:
        existing_order = Order.objects.filter(stripe_session_id=session_id, user=request.user).first()
        if existing_order:
            return render(request, "store/success.html", {"order": existing_order})
        messages.error(request, "Your cart is empty and no matching order was found.")
        return redirect("orders")

    total = sum((item.product.price * item.quantity for item in items), Decimal("0.00"))
    # Do not create an order from a cart that changed after checkout began.
    if session.get("currency") != "usd" or session.get("amount_total") != int(total * 100):
        messages.error(request, "Your cart changed after checkout. Contact support so we can verify the payment.")
        return redirect("cart")

    order, created = Order.objects.get_or_create(
        stripe_session_id=session_id,
        defaults={"user": request.user, "total": total},
    )
    if created:
        for item in items:
            OrderItem.objects.create(
                order=order,
                product=item.product.title,
                price=item.product.price,
                quantity=item.quantity,
            )
        CartItem.objects.filter(pk__in=[item.pk for item in items], cart=cart).delete()

    return render(request, "store/success.html", {"order": order})


@login_required(login_url="/login/")
def order_history(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items").order_by("-created_at")
    return render(request, "store/orders.html", {"orders": orders})
