from django import forms
from .models import Equipment


class EquipmentForm(forms.ModelForm):
    class Meta:
        model = Equipment
        fields = ["inventory_number", "name", "location", "responsible", "status"]
        widgets = {
            "inventory_number": forms.TextInput(attrs={"placeholder": "Например, ПК-011"}),
            "name": forms.TextInput(attrs={"placeholder": "Например, системный блок Lenovo"}),
            "location": forms.TextInput(attrs={"placeholder": "Например, аудитория 204"}),
            "responsible": forms.TextInput(attrs={"placeholder": "Фамилия и инициалы"}),
        }
