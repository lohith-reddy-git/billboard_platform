from django.urls import path
from . import views

app_name = "bookings"

urlpatterns = [
    path("",                  views.my_bookings,    name="my_bookings"),
    path("create/<int:pk>/",  views.create_booking, name="create"),
    path("detail/<int:pk>/",  views.booking_detail, name="detail"),
]
