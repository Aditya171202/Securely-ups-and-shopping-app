from django.urls import path
from . import views

app_name = "shop"

urlpatterns = [
    path("", views.shop_index, name="index"),
    path("product/<slug:slug>/", views.product_detail, name="product_detail"),
    path("create-checkout-session/", views.create_checkout_session, name="create_checkout_session"),
    path("success/", views.checkout_success, name="checkout_success"),
]

