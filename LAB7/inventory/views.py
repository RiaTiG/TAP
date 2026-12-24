from django.contrib import messages
from django.db.models import Q
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import EquipmentFilterForm, EquipmentForm
from .models import Equipment


@require_http_methods(["GET"])
def equipment_list(request):
    filters = EquipmentFilterForm(request.GET)
    items = Equipment.objects.none()
    if filters.is_valid():
        items = Equipment.objects.all()
        query = filters.cleaned_data["q"]
        if query:
            items = items.filter(
                Q(inventory_number__icontains=query) | Q(name__icontains=query)
                | Q(location__icontains=query) | Q(responsible__icontains=query)
            )
        if filters.cleaned_data["status"]:
            items = items.filter(status=filters.cleaned_data["status"])
        if filters.cleaned_data["location"]:
            items = items.filter(location=filters.cleaned_data["location"])
    return render(request, "inventory/equipment_list.html", {"items": items, "filters": filters})


@require_http_methods(["GET", "POST"])
def equipment_create(request):
    form = EquipmentForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        item = form.save()
        messages.success(request, f"Оборудование {item.inventory_number} добавлено.")
        return redirect("inventory:list")
    return render(request, "inventory/equipment_form.html", {"form": form})
