from django.urls import path
from . import views
app_name = "payments"
urlpatterns = [
    path("", views.payment_home, name="home"),
    path("checkout/<int:pk>/", views.checkout, name="checkout"),
    path("success/", views.payment_success, name="success"),
    path("success/<int:pk>/", views.success_page, name="success_page"),
]
