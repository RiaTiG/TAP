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


class EquipmentFilterForm(forms.Form):
    q = forms.CharField(
        label="Поиск по каталогу", required=False, max_length=120,
        widget=forms.TextInput(attrs={
            "type": "search", "placeholder": "Номер, наименование или ответственный",
        }),
    )
    status = forms.ChoiceField(
        label="Состояние", required=False,
        choices=[("", "Все состояния"), *Equipment.Status.choices],
        error_messages={"invalid_choice": "Выберите состояние из списка."},
    )
    location = forms.ChoiceField(
        label="Место размещения", required=False,
        error_messages={"invalid_choice": "Выберите место из списка."},
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        locations = Equipment.objects.order_by("location").values_list("location", flat=True).distinct()
        self.fields["location"].choices = [("", "Все места"), *((value, value) for value in locations)]
