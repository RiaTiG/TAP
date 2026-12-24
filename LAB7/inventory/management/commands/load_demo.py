from django.core.management.base import BaseCommand

from inventory.models import Equipment


class Command(BaseCommand):
    help = "Добавить пять записей для проверки CI/CD на отдельном стенде ЛР7."

    def handle(self, *args, **options):
        rows = [
            ("L7-PC-001", "Компьютер Lenovo", "Аудитория 204", "Пинский Д. А.", "in_use"),
            ("L7-MON-002", "Монитор Samsung", "Аудитория 204", "Пинский Д. А.", "in_repair"),
            ("L7-PR-003", "Принтер HP", "Склад 1", "Лаборант", "in_storage"),
            ("L7-PC-004", "Компьютер Dell", "Аудитория 205", "Пинский Д. А.", "in_use"),
            ("L7-SCAN-005", "Сканер Canon", "Склад 1", "Лаборант", "in_repair"),
        ]
        created = 0
        for number, name, location, responsible, status in rows:
            _, added = Equipment.objects.get_or_create(
                inventory_number=number,
                defaults={"name": name, "location": location, "responsible": responsible, "status": status},
            )
            created += added
        self.stdout.write(f"Демонстрационные записи ЛР7: добавлено {created}.")
