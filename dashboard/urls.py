from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard_home, name="dashboard_home"),
    path("users/", views.users_list, name="dashboard_users"),
    path("orders/", views.orders_list, name="dashboard_orders"),
    path("products/", views.products_list, name="dashboard_products"),
    path("products/add/", views.add_product, name="dashboard_add_product"),
    path("products/delete/<int:product_id>/", views.delete_product, name="dashboard_delete_product"),
]
