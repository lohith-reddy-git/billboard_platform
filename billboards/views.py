from django.shortcuts import render, get_object_or_404, redirect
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
