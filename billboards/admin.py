from django.contrib import admin
from .models import Billboard, Location

@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ["city", "area", "pincode"]

@admin.register(Billboard)
class BillboardAdmin(admin.ModelAdmin):
    list_display  = ["title", "location", "size", "price", "status", "submitted_by"]
    list_filter   = ["status", "size"]
    list_editable = ["status", "price"]
