from django.db import models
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
