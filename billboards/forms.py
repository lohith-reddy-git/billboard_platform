from django import forms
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
