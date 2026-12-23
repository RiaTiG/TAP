from django.contrib import admin
from .models import Equipment


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ["inventory_number", "name", "location", "responsible", "status"]
    search_fields = ["inventory_number", "name", "location", "responsible"]
    list_filter = ["status"]
