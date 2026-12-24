from html.parser import HTMLParser
import os
from urllib.parse import urlencode
from urllib.request import urlopen


BASE_URL = os.environ.get("CHECK_BASE_URL", "http://127.0.0.1:8007").rstrip("/")
DEMO_IDS = {"L7-PC-001", "L7-MON-002", "L7-PR-003", "L7-PC-004", "L7-SCAN-005"}


class Catalog(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.rows = []
        self.selected = {}
        self.options = {}
        self.inputs = {}
        self.select_name = None
        self.cells = []
        self.cell = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "tr":
            self.cells = []
        elif tag == "td":
            self.cell = []
        elif tag == "select":
            self.select_name = attrs.get("name")
            self.options[self.select_name] = []
        elif tag == "option" and self.select_name:
            self.options[self.select_name].append(attrs.get("value", ""))
            if "selected" in attrs:
                self.selected[self.select_name] = attrs.get("value", "")
        elif tag == "input":
            self.inputs[attrs.get("name")] = attrs.get("value", "")

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag == "td" and self.cell is not None:
            self.cells.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and len(self.cells) == 5:
            self.rows.append(self.cells)
        elif tag == "select":
            self.select_name = None


def get(path="/", **query):
    url = BASE_URL + path + ("?" + urlencode(query) if query else "")
    with urlopen(url, timeout=10) as response:
        assert response.status == 200, f"HTTP {response.status}: {path}"
        return response.read().decode("utf-8")


def expect(label, expected, **query):
    html = get(**query)
    page = Catalog(html)
    ids = {row[0] for row in page.rows}
    assert ids & DEMO_IDS == set(expected), f"{label}: неверный состав оборудования {ids}"
    if query.get("location"):
        assert all(row[2] == query["location"] for row in page.rows), f"{label}: чужое место размещения"
        assert page.selected.get("location") == query["location"], "Выбор места не сохранён"
    if query.get("status"):
        assert page.selected.get("status") == query["status"], "Выбор состояния не сохранён"
    if query.get("q"):
        assert page.inputs.get("q") == query["q"], "Поисковый запрос не сохранён"
    if not expected:
        assert not page.rows and "Оборудование не найдено." in html, "Ожидается пустой каталог"
    print(f"PASS: {label}", flush=True)
    return page


page = expect("каталог и демонстрационные записи", DEMO_IDS)
assert "location" in page.options, "В каталоге отсутствует фильтр места размещения"
assert len(page.options["location"]) == len(set(page.options["location"])), "Места размещения дублируются"
expect("место: Аудитория 204", {"L7-PC-001", "L7-MON-002"}, location="Аудитория 204")
expect("место: Склад 1", {"L7-PR-003", "L7-SCAN-005"}, location="Склад 1")
expect("место и состояние", {"L7-PC-001"}, location="Аудитория 204", status="in_use")
expect("место и поиск", {"L7-MON-002"}, location="Аудитория 204", q="Монитор")
expect("несовместимые условия", set(), location="Аудитория 204", status="in_use", q="Монитор")
expect("поиск без совпадений", set(), q="LR7-NO-SUCH-EQUIPMENT-9C3F")
for field, message in (("location", "Выберите место из списка."), ("status", "Выберите состояние из списка.")):
    html = get(**{field: "LR7-INVALID-CHOICE"})
    assert message in html and not Catalog(html).rows, f"Неверное значение {field} не отклонено"
    print(f"PASS: неверное значение {field}", flush=True)
assert 'name="inventory_number"' in get("/equipment/add/"), "Форма добавления недоступна"
assert ".filters" in get("/static/inventory/style.css"), "Стили недоступны"
print("PASS: форма добавления и CSS", flush=True)
print("Проверки HTTP завершены успешно: 10.", flush=True)
