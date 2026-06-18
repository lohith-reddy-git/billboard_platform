import os

files = {
    'billboards/models.py': '''from django.db import models

class Location(models.Model):
    city = models.CharField(max_length=100)
    area = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)
    landmark = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.area}, {self.city}"


class Billboard(models.Model):
    SIZE_CHOICES = [
        ('small',  'Small - 10x5 ft'),
        ('medium', 'Medium - 20x10 ft'),
        ('large',  'Large - 40x20 ft'),
        ('extra',  'Extra Large - 60x30 ft'),
    ]
    STATUS_CHOICES = [
        ('available',   'Available'),
        ('booked',      'Booked'),
        ('maintenance', 'Under Maintenance'),
    ]

    title       = models.CharField(max_length=200)
    location    = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='billboards')
    size        = models.CharField(max_length=20, choices=SIZE_CHOICES)
    price       = models.DecimalField(max_digits=10, decimal_places=2)
    status      = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    image       = models.ImageField(upload_to='billboards/', blank=True, null=True)
    description = models.TextField(blank=True)
    facing      = models.CharField(max_length=50, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.location}"
''',

    'billboards/views.py': '''from django.shortcuts import render, get_object_or_404
from .models import Billboard, Location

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
''',

    'billboards/admin.py': '''from django.contrib import admin
from .models import Billboard, Location

@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ["city", "area", "pincode"]

@admin.register(Billboard)
class BillboardAdmin(admin.ModelAdmin):
    list_display = ["title", "location", "size", "price", "status"]
    list_filter  = ["status", "size"]
    list_editable = ["status", "price"]
''',
}

for filepath, content in files.items():
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w') as f:
        f.write(content)
    print(f'Written: {filepath}')

print('All done!')