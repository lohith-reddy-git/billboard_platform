import os

files = {
'billboards/forms.py': '''from django import forms
from .models import Billboard, Location

class LocationForm(forms.ModelForm):
    class Meta:
        model = Location
        fields = ["city", "area", "pincode", "landmark"]
        widgets = {
            "city":     forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Bangalore"}),
            "area":     forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Marathahalli"}),
            "pincode":  forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. 560037"}),
            "landmark": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Near Forum Mall"}),
        }

class BillboardSubmitForm(forms.ModelForm):
    class Meta:
        model = Billboard
        fields = ["title", "size", "price", "image", "description", "facing"]
        widgets = {
            "title":       forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. MG Road Premium Billboard"}),
            "size":        forms.Select(attrs={"class": "form-select"}),
            "price":       forms.NumberInput(attrs={"class": "form-control", "placeholder": "Monthly price in Rs."}),
            "image":       forms.FileInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Describe the billboard location and visibility..."}),
            "facing":      forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. North, towards highway"}),
        }
''',

'billboards/models.py': '''from django.db import models
from django.contrib.auth.models import User

class Location(models.Model):
    city     = models.CharField(max_length=100)
    area     = models.CharField(max_length=100)
    pincode  = models.CharField(max_length=10)
    landmark = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.area}, {self.city}"


class Billboard(models.Model):
    SIZE_CHOICES = [
        ("small",  "Small - 10x5 ft"),
        ("medium", "Medium - 20x10 ft"),
        ("large",  "Large - 40x20 ft"),
        ("extra",  "Extra Large - 60x30 ft"),
    ]
    STATUS_CHOICES = [
        ("pending",      "Pending Approval"),
        ("available",    "Available"),
        ("booked",       "Booked"),
        ("maintenance",  "Under Maintenance"),
        ("rejected",     "Rejected"),
    ]

    title       = models.CharField(max_length=200)
    location    = models.ForeignKey(Location, on_delete=models.CASCADE, related_name="billboards")
    size        = models.CharField(max_length=20, choices=SIZE_CHOICES)
    price       = models.DecimalField(max_digits=10, decimal_places=2)
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    image       = models.ImageField(upload_to="billboards/", blank=True, null=True)
    description = models.TextField(blank=True)
    facing      = models.CharField(max_length=50, blank=True)
    submitted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="submitted_billboards")
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.location}"
''',

'billboards/views.py': '''from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Billboard, Location
from .forms import BillboardSubmitForm, LocationForm

def billboard_list(request):
    billboards = Billboard.objects.filter(status="available").select_related("location")

    city = request.GET.get("city")
    if city:
        billboards = billboards.filter(location__city__icontains=city)

    size = request.GET.get("size")
    if size:
        billboards = billboards.filter(size=size)

    max_price = request.GET.get("max_price")
    if max_price:
        billboards = billboards.filter(price__lte=max_price)

    locations = Location.objects.values_list("city", flat=True).distinct()

    context = {
        "billboards": billboards,
        "locations": locations,
        "selected_city": city,
        "selected_size": size,
        "selected_price": max_price,
    }
    return render(request, "billboards/list.html", context)


def billboard_detail(request, pk):
    billboard = get_object_or_404(Billboard, pk=pk)
    return render(request, "billboards/detail.html", {"billboard": billboard})


@login_required
def submit_billboard(request):
    if request.method == "POST":
        loc_form = LocationForm(request.POST)
        bb_form  = BillboardSubmitForm(request.POST, request.FILES)
        if loc_form.is_valid() and bb_form.is_valid():
            location  = loc_form.save()
            billboard = bb_form.save(commit=False)
            billboard.location     = location
            billboard.submitted_by = request.user
            billboard.status       = "pending"
            billboard.save()
            messages.success(request, "Your billboard has been submitted! It will be listed after admin approval.")
            return redirect("billboards:my_submissions")
    else:
        loc_form = LocationForm()
        bb_form  = BillboardSubmitForm()
    return render(request, "billboards/submit.html", {"loc_form": loc_form, "bb_form": bb_form})


@login_required
def my_submissions(request):
    billboards = Billboard.objects.filter(submitted_by=request.user).order_by("-created_at")
    return render(request, "billboards/my_submissions.html", {"billboards": billboards})
''',

'billboards/urls.py': '''from django.urls import path
from . import views

app_name = "billboards"

urlpatterns = [
    path("",             views.billboard_list,   name="list"),
    path("<int:pk>/",    views.billboard_detail, name="detail"),
    path("submit/",      views.submit_billboard, name="submit"),
    path("my-submissions/", views.my_submissions, name="my_submissions"),
]
''',

'billboards/admin.py': '''from django.contrib import admin
from .models import Billboard, Location

@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ["city", "area", "pincode"]

@admin.register(Billboard)
class BillboardAdmin(admin.ModelAdmin):
    list_display  = ["title", "location", "size", "price", "status", "submitted_by"]
    list_filter   = ["status", "size"]
    list_editable = ["status", "price"]
''',
}

templates = {
'templates/billboards/submit.html': '''{% extends 'base.html' %}
{% block title %}Submit Your Billboard{% endblock %}
{% block content %}

<div class="row justify-content-center">
  <div class="col-md-8">
    <div class="card shadow">
      <div class="card-body p-4">
        <h4 class="mb-1"><i class="bi bi-plus-circle"></i> Submit Your Billboard</h4>
        <p class="text-muted mb-4">Fill in the details below. Your billboard will be listed after admin approval.</p>

        <form method="POST" enctype="multipart/form-data">
          {% csrf_token %}

          <!-- Location Section -->
          <div class="card mb-4 border-primary">
            <div class="card-header bg-primary text-white fw-bold">
              <i class="bi bi-geo-alt"></i> Billboard Location
            </div>
            <div class="card-body">
              <div class="row g-3">
                <div class="col-md-6">
                  <label class="form-label">City <span class="text-danger">*</span></label>
                  {{ loc_form.city }}
                </div>
                <div class="col-md-6">
                  <label class="form-label">Area <span class="text-danger">*</span></label>
                  {{ loc_form.area }}
                </div>
                <div class="col-md-6">
                  <label class="form-label">Pincode <span class="text-danger">*</span></label>
                  {{ loc_form.pincode }}
                </div>
                <div class="col-md-6">
                  <label class="form-label">Landmark</label>
                  {{ loc_form.landmark }}
                </div>
              </div>
            </div>
          </div>

          <!-- Billboard Details Section -->
          <div class="card mb-4 border-success">
            <div class="card-header bg-success text-white fw-bold">
              <i class="bi bi-display"></i> Billboard Details
            </div>
            <div class="card-body">
              <div class="row g-3">
                <div class="col-md-12">
                  <label class="form-label">Billboard Title <span class="text-danger">*</span></label>
                  {{ bb_form.title }}
                </div>
                <div class="col-md-6">
                  <label class="form-label">Size <span class="text-danger">*</span></label>
                  {{ bb_form.size }}
                </div>
                <div class="col-md-6">
                  <label class="form-label">Price per Month (Rs.) <span class="text-danger">*</span></label>
                  {{ bb_form.price }}
                </div>
                <div class="col-md-6">
                  <label class="form-label">Facing Direction</label>
                  {{ bb_form.facing }}
                </div>
                <div class="col-md-6">
                  <label class="form-label">Billboard Photo</label>
                  {{ bb_form.image }}
                </div>
                <div class="col-md-12">
                  <label class="form-label">Description</label>
                  {{ bb_form.description }}
                </div>
              </div>
            </div>
          </div>

          <div class="alert alert-info">
            <i class="bi bi-info-circle"></i>
            Your billboard will be reviewed by our team and listed within 24 hours after approval.
          </div>

          <button type="submit" class="btn btn-success btn-lg w-100">
            <i class="bi bi-send"></i> Submit Billboard for Approval
          </button>
        </form>
      </div>
    </div>
  </div>
</div>
{% endblock %}''',

'templates/billboards/my_submissions.html': '''{% extends 'base.html' %}
{% block title %}My Billboard Submissions{% endblock %}
{% block content %}

<div class="d-flex justify-content-between align-items-center mb-4">
  <h3><i class="bi bi-collection"></i> My Billboard Submissions</h3>
  <a href="/billboards/submit/" class="btn btn-success">
    <i class="bi bi-plus"></i> Submit New Billboard
  </a>
</div>

{% if billboards %}
<div class="row row-cols-1 row-cols-md-3 g-4">
  {% for bb in billboards %}
  <div class="col">
    <div class="card h-100 shadow-sm">
      {% if bb.image %}
        <img src="{{ bb.image.url }}" class="card-img-top" style="height:180px; object-fit:cover;">
      {% else %}
        <div class="bg-secondary text-white d-flex align-items-center justify-content-center" style="height:180px;">
          <i class="bi bi-image fs-1"></i>
        </div>
      {% endif %}
      <div class="card-body">
        <h5 class="card-title">{{ bb.title }}</h5>
        <p class="text-muted mb-1"><i class="bi bi-geo-alt"></i> {{ bb.location }}</p>
        <p class="mb-1"><strong>Size:</strong> {{ bb.get_size_display }}</p>
        <p class="mb-2"><strong>Price:</strong> <span class="text-success fw-bold">Rs. {{ bb.price }}</span> / month</p>
        <p class="mb-0">
          <strong>Status:</strong>
          {% if bb.status == "available" %}
            <span class="badge bg-success">Approved & Live</span>
          {% elif bb.status == "pending" %}
            <span class="badge bg-warning text-dark">Pending Approval</span>
          {% elif bb.status == "rejected" %}
            <span class="badge bg-danger">Rejected</span>
          {% elif bb.status == "booked" %}
            <span class="badge bg-primary">Booked</span>
          {% else %}
            <span class="badge bg-secondary">{{ bb.get_status_display }}</span>
          {% endif %}
        </p>
      </div>
      <div class="card-footer text-muted small">
        Submitted on {{ bb.created_at|date:"d M Y" }}
      </div>
    </div>
  </div>
  {% endfor %}
</div>
{% else %}
<div class="text-center py-5">
  <i class="bi bi-display fs-1 text-muted"></i>
  <p class="mt-3 text-muted">You haven't submitted any billboards yet.</p>
  <a href="/billboards/submit/" class="btn btn-success">Submit Your First Billboard</a>
</div>
{% endif %}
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

print('\nDone!')