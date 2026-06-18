from django.contrib import admin
from .models import Booking

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display  = ["id", "user", "billboard", "status", "total_price", "created_at"]
    list_filter   = ["status"]
    list_editable = ["status"]
