from django.urls import path
from . import views

app_name = "inventory"
urlpatterns = [
    path("", views.equipment_list, name="list"),
    path("equipment/add/", views.equipment_create, name="create"),
]
