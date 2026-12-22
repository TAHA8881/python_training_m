# Практика 25 — Локальное сохранение состояния в JSON
# ЗАДАЧА: Список покупок с сохранением
# Откройте соответствующий lessons/25_json.md перед работой.
# TODO помечает места, которые нужно дополнить самостоятельно.
"""
Храните товары в JSON-файле в каталоге данных приложения.
При старте загружайте ранее добавленные записи, при отсутствии файла открывайте пустой список.
Реализуйте добавление и удаление товара, сохраняйте после каждого изменения.
Обработайте повреждённый JSON без падения окна и покажите сообщение.
"""
import json, os
from pathlib import Path
import flet as ft

DATA_DIR = Path(os.getenv("FLET_APP_STORAGE_DATA") or (Path.home() / ".flet_academy"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DATA_FILE = DATA_DIR / "shopping_list.json"


def load_items() -> tuple[list[str], str | None]:
    # TODO: загрузка с обработкой FileNotFoundError и JSONDecodeError
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return [], None
    except json.JSONDecodeError:
        return [], "Файл списка повреждён, открыт пустой список"
    if not isinstance(data, list):
        return [], "Файл списка повреждён, открыт пустой список"
    return [str(x) for x in data], None


def save_items(items: list[str]) -> None:
    # TODO: json.dumps + запись UTF-8.
    DATA_FILE.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def main(page: ft.Page):
    items, load_error = load_items()
    new_item = ft.TextField(label="Товар")
    current = ft.Column()

    def notify(text: str):
        page.snack_bar = ft.SnackBar(ft.Text(text))
        page.snack_bar.open = True
        page.update()

    def render():
        current.controls = [
            ft.Row([
                ft.Text(item, expand=True),
                ft.IconButton(ft.Icons.DELETE, on_click=lambda e, name=item: remove_item(name))
            ])
            for item in items
        ]
        page.update()

    def add_item(e):
        # TODO: добавление, save_items(), render().
        name = new_item.value.strip()
        if name:
            items.append(name)
            new_item.value = ""
            new_item.focus()
            save_items(items)
        else:
            notify("Введите название товара")
        render()

    def remove_item(name: str):
        if name in items:
            items.remove(name)
            save_items(items)
        render()

    render()
    page.add(ft.Row([new_item, ft.Button("Добавить", on_click=add_item)]), current)
    if load_error:
        notify(load_error)


ft.run(main)