from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("categories/", views.categories_view, name="categories"),
    path("category/<slug:category_slug>/", views.category_detail, name="category_detail"),
    path("product/<int:product_id>/", views.product_detail, name="product_detail"),
    path("signup/", views.signup_view, name="signup"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("cart/", views.cart_view, name="cart"),
    path("add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("update/<int:item_id>/", views.update_quantity, name="update_quantity"),
    path("remove/<int:item_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("checkout/", views.create_checkout_session, name="checkout"),
    path("success/", views.success, name="success"),
    path("orders/", views.order_history, name="orders"),
]
