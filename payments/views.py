from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.conf import settings
from bookings.models import Booking
from .models import Payment
import razorpay

client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

@login_required
def checkout(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    amount = int(booking.total_price * 100)
    order = client.order.create({"amount": amount, "currency": "INR", "payment_capture": 1})
    payment, created = Payment.objects.get_or_create(
        booking=booking,
        defaults={"amount": booking.total_price, "razorpay_order_id": order["id"]}
    )
    if not created:
        payment.razorpay_order_id = order["id"]
        payment.save()
    return render(request, "payments/checkout.html", {
        "booking": booking, "razorpay_order_id": order["id"],
        "razorpay_key_id": settings.RAZORPAY_KEY_ID,
        "amount": amount, "amount_display": booking.total_price,
    })

@csrf_exempt
def payment_success(request):
    if request.method == "POST":
        data = request.POST
        try:
            client.utility.verify_payment_signature({
                "razorpay_order_id":   data.get("razorpay_order_id"),
                "razorpay_payment_id": data.get("razorpay_payment_id"),
                "razorpay_signature":  data.get("razorpay_signature"),
            })
            payment = Payment.objects.get(razorpay_order_id=data.get("razorpay_order_id"))
            payment.razorpay_payment_id = data.get("razorpay_payment_id")
            payment.razorpay_signature  = data.get("razorpay_signature")
            payment.status = "success"
            payment.save()
            booking = payment.booking
            booking.status = "confirmed"
            booking.billboard.status = "booked"
            booking.billboard.save()
            booking.save()
            messages.success(request, "Payment successful! Booking confirmed.")
            return redirect("payments:success_page", pk=payment.pk)
        except Exception:
            messages.error(request, "Payment verification failed.")
            return redirect("bookings:my_bookings")
    return redirect("bookings:my_bookings")

@login_required
def success_page(request, pk):
    payment = get_object_or_404(Payment, pk=pk, booking__user=request.user)
    return render(request, "payments/success.html", {"payment": payment})

def payment_home(request):
    return redirect("bookings:my_bookings")
