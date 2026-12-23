from django.db import models


class Equipment(models.Model):
    class Status(models.TextChoices):
        IN_USE = "in_use", "В работе"
        IN_REPAIR = "in_repair", "В ремонте"
        IN_STORAGE = "in_storage", "На складе"

    inventory_number = models.CharField(
        "Инвентарный номер", max_length=32, unique=True,
        error_messages={"unique": "Оборудование с таким инвентарным номером уже зарегистрировано."},
    )
    name = models.CharField("Наименование", max_length=150)
    location = models.CharField("Место размещения", max_length=80)
    responsible = models.CharField("Ответственный", max_length=100)
    status = models.CharField("Состояние", max_length=16, choices=Status.choices, default=Status.IN_USE)
    created_at = models.DateTimeField("Дата добавления", auto_now_add=True)

    class Meta:
        ordering = ["inventory_number"]
        verbose_name = "Оборудование"
        verbose_name_plural = "Оборудование"

    def clean(self):
        super().clean()
        self.inventory_number = self.inventory_number.strip().upper()

    def __str__(self):
        return f"{self.inventory_number} — {self.name}"
