from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from bookings.models import Booking
from payments.models import Payment
from billboards.models import Billboard

def is_staff(user):
    return user.is_staff

@login_required
@user_passes_test(is_staff)
def dashboard(request):
    bookings = Booking.objects.all().select_related("user", "billboard").order_by("-created_at")
    total_bookings  = bookings.count()
    confirmed       = bookings.filter(status="confirmed").count()
    live            = bookings.filter(status="live").count()
    pending         = bookings.filter(status="pending").count()
    context = {
        "bookings": bookings,
        "total_bookings": total_bookings,
        "confirmed": confirmed,
        "live": live,
        "pending": pending,
    }
    return render(request, "management/dashboard.html", context)

@login_required
@user_passes_test(is_staff)
def update_booking_status(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    if request.method == "POST":
        new_status = request.POST.get("status")
        booking.status = new_status
        if new_status == "live":
            booking.billboard.status = "booked"
            booking.billboard.save()
        elif new_status == "completed":
            booking.billboard.status = "available"
            booking.billboard.save()
        booking.save()
        messages.success(request, f"Booking #{pk} status updated to {new_status}.")
    return redirect("management:dashboard")

@login_required
@user_passes_test(is_staff)
def booking_detail(request, pk):
    booking = get_object_or_404(Booking, pk=pk)
    return render(request, "management/booking_detail.html", {"booking": booking})
