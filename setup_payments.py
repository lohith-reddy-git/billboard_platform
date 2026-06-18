import os

files = {
'payments/models.py': '''from django.db import models
from bookings.models import Booking

class Payment(models.Model):
    STATUS_CHOICES = [("created","Created"),("success","Success"),("failed","Failed")]
    booking             = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name="payment")
    razorpay_order_id   = models.CharField(max_length=200, blank=True)
    razorpay_payment_id = models.CharField(max_length=200, blank=True)
    razorpay_signature  = models.CharField(max_length=500, blank=True)
    amount              = models.DecimalField(max_digits=10, decimal_places=2)
    status              = models.CharField(max_length=20, choices=STATUS_CHOICES, default="created")
    created_at          = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f"Payment #{self.pk} - {self.status}"
''',

'payments/views.py': '''from django.shortcuts import render, redirect, get_object_or_404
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
''',

'payments/urls.py': '''from django.urls import path
from . import views
app_name = "payments"
urlpatterns = [
    path("", views.payment_home, name="home"),
    path("checkout/<int:pk>/", views.checkout, name="checkout"),
    path("success/", views.payment_success, name="success"),
    path("success/<int:pk>/", views.success_page, name="success_page"),
]
''',

'payments/admin.py': '''from django.contrib import admin
from .models import Payment
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ["id", "booking", "amount", "status", "created_at"]
    list_filter  = ["status"]
''',

'templates/payments/checkout.html': """{% extends 'base.html' %}
{% block title %}Checkout{% endblock %}
{% block content %}
<div class="row justify-content-center">
  <div class="col-md-7">
    <div class="card shadow">
      <div class="card-body p-4">
        <h4 class="mb-4 text-center"><i class="bi bi-credit-card"></i> Complete Payment</h4>
        <div class="alert alert-info">
          <h6 class="fw-bold">Booking Summary</h6>
          <p class="mb-1"><strong>Billboard:</strong> {{ booking.billboard.title }}</p>
          <p class="mb-1"><strong>Location:</strong> {{ booking.billboard.location }}</p>
          <p class="mb-1"><strong>Duration:</strong> {{ booking.duration }} month(s)</p>
          <p class="mb-0"><strong>Total:</strong> <span class="text-success fw-bold fs-5">Rs. {{ amount_display }}</span></p>
        </div>
        <button id="payBtn" class="btn btn-success btn-lg w-100 mt-3">
          <i class="bi bi-lock"></i> Pay Rs. {{ amount_display }} Securely
        </button>
        <p class="text-center text-muted mt-3"><small><i class="bi bi-shield-check"></i> Secured by Razorpay</small></p>
      </div>
    </div>
  </div>
</div>
<script src="https://checkout.razorpay.com/v1/checkout.js"></script>
<script>
document.getElementById("payBtn").addEventListener("click", function() {
  var options = {
    key: "{{ razorpay_key_id }}",
    amount: {{ amount }},
    currency: "INR",
    name: "BillboardHub",
    description: "Billboard Booking #{{ booking.pk }}",
    order_id: "{{ razorpay_order_id }}",
    handler: function(response) {
      var form = document.createElement("form");
      form.method = "POST";
      form.action = "/payments/success/";
      var fields = {
        "razorpay_order_id": response.razorpay_order_id,
        "razorpay_payment_id": response.razorpay_payment_id,
        "razorpay_signature": response.razorpay_signature,
        "csrfmiddlewaretoken": "{{ csrf_token }}"
      };
      for (var key in fields) {
        var input = document.createElement("input");
        input.type = "hidden"; input.name = key; input.value = fields[key];
        form.appendChild(input);
      }
      document.body.appendChild(form);
      form.submit();
    },
    prefill: { name: "{{ request.user.get_full_name }}", email: "{{ request.user.email }}" },
    theme: { color: "#0d6efd" }
  };
  new Razorpay(options).open();
});
</script>
{% endblock %}""",

'templates/payments/success.html': """{% extends 'base.html' %}
{% block title %}Payment Successful{% endblock %}
{% block content %}
<div class="row justify-content-center">
  <div class="col-md-7">
    <div class="card shadow text-center">
      <div class="card-body p-5">
        <i class="bi bi-check-circle-fill text-success" style="font-size:4rem;"></i>
        <h3 class="mt-3 text-success">Payment Successful!</h3>
        <p class="text-muted">Your billboard booking is now confirmed.</p>
        <table class="table table-bordered mt-4 text-start">
          <tr><th>Booking ID</th><td>#{{ payment.booking.pk }}</td></tr>
          <tr><th>Billboard</th><td>{{ payment.booking.billboard.title }}</td></tr>
          <tr><th>Amount Paid</th><td class="text-success fw-bold">Rs. {{ payment.amount }}</td></tr>
          <tr><th>Payment ID</th><td>{{ payment.razorpay_payment_id }}</td></tr>
          <tr><th>Status</th><td><span class="badge bg-success">Confirmed</span></td></tr>
        </table>
        <a href="/bookings/" class="btn btn-primary mt-3">View My Bookings</a>
        <a href="/billboards/" class="btn btn-outline-secondary mt-3 ms-2">Browse More</a>
      </div>
    </div>
  </div>
</div>
{% endblock %}""",
}

for filepath, content in files.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w') as f:
        f.write(content)
    print(f'Written: {filepath}')

print('\nAll payments files created!')