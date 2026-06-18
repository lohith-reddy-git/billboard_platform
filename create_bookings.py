import os

files = {
    'bookings/models.py': '''from django.db import models
from django.contrib.auth.models import User
from billboards.models import Billboard

class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending',   'Pending Payment'),
        ('confirmed', 'Confirmed'),
        ('live',      'Live'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    AD_TYPE_CHOICES = [
        ('upload', 'Upload Ready File'),
        ('custom', 'Custom Text Design'),
    ]

    user        = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    billboard   = models.ForeignKey(Billboard, on_delete=models.CASCADE, related_name='bookings')
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    ad_type     = models.CharField(max_length=20, choices=AD_TYPE_CHOICES)
    ad_file     = models.ImageField(upload_to='ads/', blank=True, null=True)
    ad_text     = models.TextField(blank=True)
    ad_tagline  = models.CharField(max_length=200, blank=True)
    duration    = models.PositiveIntegerField(default=1, help_text='Duration in months')
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Booking #{self.pk} - {self.user.username} - {self.billboard.title}"
''',

    'bookings/views.py': '''from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Booking
from billboards.models import Billboard

@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "bookings/my_bookings.html", {"bookings": bookings})

@login_required
def create_booking(request, pk):
    billboard = get_object_or_404(Billboard, pk=pk, status="available")
    if request.method == "POST":
        ad_type    = request.POST.get("ad_type")
        ad_text    = request.POST.get("ad_text", "")
        ad_tagline = request.POST.get("ad_tagline", "")
        duration   = int(request.POST.get("duration", 1))
        ad_file    = request.FILES.get("ad_file")
        total_price = billboard.price * duration

        booking = Booking.objects.create(
            user        = request.user,
            billboard   = billboard,
            ad_type     = ad_type,
            ad_file     = ad_file,
            ad_text     = ad_text,
            ad_tagline  = ad_tagline,
            duration    = duration,
            total_price = total_price,
        )
        messages.success(request, "Booking created! Please complete payment.")
        return redirect("payments:checkout", pk=booking.pk)

    return render(request, "bookings/create.html", {"billboard": billboard})

@login_required
def booking_detail(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    return render(request, "bookings/detail.html", {"booking": booking})
''',

    'bookings/urls.py': '''from django.urls import path
from . import views

app_name = "bookings"

urlpatterns = [
    path("",                  views.my_bookings,    name="my_bookings"),
    path("create/<int:pk>/",  views.create_booking, name="create"),
    path("detail/<int:pk>/",  views.booking_detail, name="detail"),
]
''',

    'bookings/admin.py': '''from django.contrib import admin
from .models import Booking

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display  = ["id", "user", "billboard", "status", "total_price", "created_at"]
    list_filter   = ["status"]
    list_editable = ["status"]
''',
}

for filepath, content in files.items():
    with open(filepath, 'w') as f:
        f.write(content)
    print(f'Written: {filepath}')

print('All done!')
