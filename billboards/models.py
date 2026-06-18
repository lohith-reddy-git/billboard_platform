from django.db import models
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
