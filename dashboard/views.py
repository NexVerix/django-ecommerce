from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from store.models import Order, Product


def admin_required(view):
    return user_passes_test(lambda user: user.is_authenticated and user.is_staff)(view)


@admin_required
def dashboard_home(request):
    sales = sum((order.total for order in Order.objects.all()), Decimal("0.00"))
    return render(request, "dashboard/home.html", {
        "users": get_user_model().objects.count(),
        "orders": Order.objects.count(),
        "sales": sales,
    })


@admin_required
def users_list(request):
    return render(request, "dashboard/users.html", {"users": get_user_model().objects.all()})


@admin_required
def orders_list(request):
    return render(request, "dashboard/orders.html", {"orders": Order.objects.select_related("user").prefetch_related("items").all()})


@admin_required
def products_list(request):
    return render(request, "dashboard/products.html", {"products": Product.objects.all()})


@require_POST
@admin_required
def add_product(request):
    title = request.POST.get("title", "").strip()
    image = request.POST.get("image", "").strip()
    category = request.POST.get("category", "general").strip() or "general"
    try:
        price = Decimal(request.POST.get("price", ""))
        if price < 0:
            raise InvalidOperation
    except (InvalidOperation, TypeError, ValueError):
        messages.error(request, "Enter a valid product price.")
        return redirect("dashboard_products")
    if not title or not image:
        messages.error(request, "Product title and image URL are required.")
        return redirect("dashboard_products")
    Product.objects.create(title=title, price=price, image=image, category=category)
    messages.success(request, "Product added.")
    return redirect("dashboard_products")


@require_POST
@admin_required
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    product.delete()
    messages.success(request, "Product deleted.")
    return redirect("dashboard_products")
