import os

files = {
'management/views.py': '''from django.shortcuts import render, redirect, get_object_or_404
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
''',

'management/urls.py': '''from django.urls import path
from . import views
app_name = "management"
urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("booking/<int:pk>/", views.booking_detail, name="booking_detail"),
    path("booking/<int:pk>/update/", views.update_booking_status, name="update_status"),
]
''',
}

templates = {
'templates/management/dashboard.html': '''{% extends 'base.html' %}
{% block title %}Management Dashboard{% endblock %}
{% block content %}
<h2 class="mb-4"><i class="bi bi-speedometer2"></i> Management Dashboard</h2>

<!-- Stats -->
<div class="row g-3 mb-4">
    <div class="col-md-3">
        <div class="card text-white bg-primary shadow">
            <div class="card-body text-center">
                <h2>{{ total_bookings }}</h2>
                <p class="mb-0">Total Bookings</p>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card text-white bg-warning shadow">
            <div class="card-body text-center">
                <h2>{{ pending }}</h2>
                <p class="mb-0">Pending</p>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card text-white bg-success shadow">
            <div class="card-body text-center">
                <h2>{{ confirmed }}</h2>
                <p class="mb-0">Confirmed</p>
            </div>
        </div>
    </div>
    <div class="col-md-3">
        <div class="card text-white bg-info shadow">
            <div class="card-body text-center">
                <h2>{{ live }}</h2>
                <p class="mb-0">Live</p>
            </div>
        </div>
    </div>
</div>

<!-- Bookings Table -->
<div class="card shadow">
    <div class="card-body">
        <h5 class="mb-3">All Bookings</h5>
        <div class="table-responsive">
            <table class="table table-bordered table-hover">
                <thead class="table-dark">
                    <tr>
                        <th>#</th>
                        <th>Customer</th>
                        <th>Billboard</th>
                        <th>Location</th>
                        <th>Duration</th>
                        <th>Amount</th>
                        <th>Status</th>
                        <th>Date</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {% for booking in bookings %}
                    <tr>
                        <td>{{ booking.pk }}</td>
                        <td>{{ booking.user.get_full_name|default:booking.user.username }}</td>
                        <td>{{ booking.billboard.title }}</td>
                        <td>{{ booking.billboard.location }}</td>
                        <td>{{ booking.duration }} mo</td>
                        <td>Rs. {{ booking.total_price }}</td>
                        <td>
                            {% if booking.status == "confirmed" %}
                                <span class="badge bg-success">Confirmed</span>
                            {% elif booking.status == "pending" %}
                                <span class="badge bg-warning text-dark">Pending</span>
                            {% elif booking.status == "live" %}
                                <span class="badge bg-primary">Live</span>
                            {% elif booking.status == "completed" %}
                                <span class="badge bg-secondary">Completed</span>
                            {% else %}
                                <span class="badge bg-danger">{{ booking.status }}</span>
                            {% endif %}
                        </td>
                        <td>{{ booking.created_at|date:"d M Y" }}</td>
                        <td>
                            <a href="/management/booking/{{ booking.pk }}/" class="btn btn-sm btn-outline-primary">View</a>
                            <form method="POST" action="/management/booking/{{ booking.pk }}/update/" class="d-inline">
                                {% csrf_token %}
                                <select name="status" class="form-select form-select-sm d-inline w-auto">
                                    <option value="pending"   {% if booking.status == "pending"   %}selected{% endif %}>Pending</option>
                                    <option value="confirmed" {% if booking.status == "confirmed" %}selected{% endif %}>Confirmed</option>
                                    <option value="live"      {% if booking.status == "live"      %}selected{% endif %}>Live</option>
                                    <option value="completed" {% if booking.status == "completed" %}selected{% endif %}>Completed</option>
                                    <option value="cancelled" {% if booking.status == "cancelled" %}selected{% endif %}>Cancelled</option>
                                </select>
                                <button type="submit" class="btn btn-sm btn-success">Update</button>
                            </form>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</div>
{% endblock %}''',

'templates/management/booking_detail.html': '''{% extends 'base.html' %}
{% block title %}Booking #{{ booking.pk }} Detail{% endblock %}
{% block content %}
<div class="row justify-content-center">
    <div class="col-md-8">
        <div class="card shadow">
            <div class="card-body p-4">
                <h4 class="mb-4">Booking #{{ booking.pk }} — Management View</h4>
                <table class="table table-bordered">
                    <tr><th>Customer</th><td>{{ booking.user.get_full_name }} ({{ booking.user.email }})</td></tr>
                    <tr><th>Billboard</th><td>{{ booking.billboard.title }}</td></tr>
                    <tr><th>Location</th><td>{{ booking.billboard.location }}</td></tr>
                    <tr><th>Size</th><td>{{ booking.billboard.get_size_display }}</td></tr>
                    <tr><th>Duration</th><td>{{ booking.duration }} month(s)</td></tr>
                    <tr><th>Total Amount</th><td class="text-success fw-bold">Rs. {{ booking.total_price }}</td></tr>
                    <tr><th>Ad Type</th><td>{{ booking.get_ad_type_display }}</td></tr>
                    <tr><th>Status</th><td><span class="badge bg-success">{{ booking.get_status_display }}</span></td></tr>
                    <tr><th>Booked On</th><td>{{ booking.created_at|date:"d M Y H:i" }}</td></tr>
                </table>

                {% if booking.ad_file %}
                    <h6 class="mt-3">Ad Image:</h6>
                    <img src="{{ booking.ad_file.url }}" class="img-fluid rounded" style="max-height:300px;">
                {% endif %}
                {% if booking.ad_text %}
                    <h6 class="mt-3">Ad Text:</h6>
                    <p class="fw-bold fs-5">{{ booking.ad_text }}</p>
                    <p class="text-muted">{{ booking.ad_tagline }}</p>
                {% endif %}

                <!-- Update Status -->
                <div class="mt-4">
                    <h6>Update Status:</h6>
                    <form method="POST" action="/management/booking/{{ booking.pk }}/update/" class="d-flex gap-2">
                        {% csrf_token %}
                        <select name="status" class="form-select w-auto">
                            <option value="pending"   {% if booking.status == "pending"   %}selected{% endif %}>Pending</option>
                            <option value="confirmed" {% if booking.status == "confirmed" %}selected{% endif %}>Confirmed</option>
                            <option value="live"      {% if booking.status == "live"      %}selected{% endif %}>Live</option>
                            <option value="completed" {% if booking.status == "completed" %}selected{% endif %}>Completed</option>
                            <option value="cancelled" {% if booking.status == "cancelled" %}selected{% endif %}>Cancelled</option>
                        </select>
                        <button type="submit" class="btn btn-success">Update</button>
                    </form>
                </div>

                <a href="/management/" class="btn btn-outline-secondary mt-3">Back to Dashboard</a>
            </div>
        </div>
    </div>
</div>
{% endblock %}''',
}

for filepath, content in files.items():
    with open(filepath, 'w') as f:
        f.write(content)
    print(f'Written: {filepath}')

for filepath, content in templates.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w') as f:
        f.write(content)
    print(f'Created: {filepath}')

print('\nManagement app ready!')