from django import forms
from .models import Vehicle


class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = [
            "plate_number",
            "vehicle_type",
            "capacity",
            "status",
            "driver",
            "dispatcher",
        ]
        widgets = {
            "plate_number": forms.TextInput(attrs={"class": "form-control", "placeholder": "如：京A-00001"}),
            "vehicle_type": forms.TextInput(attrs={"class": "form-control", "placeholder": "如：冷藏车/冷冻车"}),
            "capacity": forms.NumberInput(attrs={"class": "form-control", "step": "0.1", "min": "0"}),
            "status": forms.Select(attrs={"class": "form-select"}),
            "driver": forms.Select(attrs={"class": "form-select"}),
            "dispatcher": forms.Select(attrs={"class": "form-select"}),
        }
