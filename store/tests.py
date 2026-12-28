from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Cart, CartItem, Product


class StoreSecurityTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="customer", password="strong-test-password")
        self.other_user = get_user_model().objects.create_user(username="other", password="strong-test-password")
        self.product = Product.objects.create(
            title="Test item",
            price=Decimal("12.50"),
            image="https://example.com/item.png",
            category="test",
        )
        self.cart = Cart.objects.create(user=self.user)
        self.item = CartItem.objects.create(cart=self.cart, product=self.product, quantity=1)

    def test_cart_requires_login(self):
        response = self.client.get(reverse("cart"))
        self.assertEqual(response.status_code, 302)

    def test_user_cannot_update_another_users_cart_item(self):
        self.client.force_login(self.other_user)
        response = self.client.post(reverse("update_quantity", args=[self.item.pk]), {"quantity": 5})
        self.assertEqual(response.status_code, 404)
        self.item.refresh_from_db()
        self.assertEqual(self.item.quantity, 1)

    def test_user_cannot_remove_another_users_cart_item(self):
        self.client.force_login(self.other_user)
        response = self.client.post(reverse("remove_from_cart", args=[self.item.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(CartItem.objects.filter(pk=self.item.pk).exists())

    def test_cart_mutations_reject_get_requests(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("remove_from_cart", args=[self.item.pk]))
        self.assertEqual(response.status_code, 405)
        self.assertTrue(CartItem.objects.filter(pk=self.item.pk).exists())

    def test_quantity_must_be_positive_and_bounded(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("update_quantity", args=[self.item.pk]), {"quantity": 0})
        self.assertEqual(response.status_code, 400)
        self.item.refresh_from_db()
        self.assertEqual(self.item.quantity, 1)

    @patch("store.views.fetch_products", return_value=[])
    def test_home_page_loads_when_product_api_returns_no_data(self, _mock_fetch):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
