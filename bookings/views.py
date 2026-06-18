from django.shortcuts import render, redirect, get_object_or_404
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
