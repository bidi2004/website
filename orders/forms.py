from django import forms
from users.models import User
from vehicle.models import Vehicle
from .models import Order


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            'order_number',
            'customer',
            'vehicle',
            'sender_name',
            'sender_phone',
            'sender_address',
            'receiver_name',
            'receiver_phone',
            'receiver_address',
            'status',
        ]
        widgets = {
            'order_number': forms.TextInput(attrs={'class': 'form-control'}),
            'customer': forms.Select(attrs={'class': 'form-select'}),
            'vehicle': forms.Select(attrs={'class': 'form-select'}),
            'sender_name': forms.TextInput(attrs={'class': 'form-control'}),
            'sender_phone': forms.TextInput(attrs={'class': 'form-control'}),
            'sender_address': forms.TextInput(attrs={'class': 'form-control'}),
            'receiver_name': forms.TextInput(attrs={'class': 'form-control'}),
            'receiver_phone': forms.TextInput(attrs={'class': 'form-control'}),
            'receiver_address': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['customer'].queryset = User.objects.filter(role='customer', is_active=True)
        self.fields['vehicle'].queryset = Vehicle.objects.all()
        self.fields['vehicle'].required = False
