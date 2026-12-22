# Практика 24 — Модели данных и разделение ответственности
# ЗАДАЧА: Модель оборудования компьютерного класса
# Откройте соответствующий lessons/24_models.md перед работой.
# TODO помечает места, которые нужно дополнить самостоятельно.
'''
Создайте dataclass Computer с полями id, room, is_working.
Сделайте чистую функцию count_broken(computers).
Покажите в интерфейсе список компьютеров и число неисправных.
Добавьте кнопку, меняющую состояние одного компьютера, затем обновляющую экран.
'''
from dataclasses import dataclass
import flet as ft

@dataclass
class Computer:
    id: int
    room: str
    is_working: bool

COMPUTERS = [Computer(1, "201", True), Computer(2, "203", False), Computer(3, "202", False)]

def count_broken(computers: list[Computer]) -> int:
    # TODO: чистая функция без Flet.
    return sum(1 for c in computers if not c.is_working)

def build_computer_row(comp: Computer, on_toggle):
    status = "Работает" if comp.is_working else "Неисправен"
    return ft.Row(controls=[
        ft.Text(f"ПК {comp.id} (ауд. {comp.room}): {status}"),
        ft.Button(content="Переключить", on_click=lambda e, c=comp: on_toggle(c)),
    ])

def main(page: ft.Page):
    info = ft.Text()

    def refresh():
        info.value = f"Неисправных: {count_broken(COMPUTERS)}"
        page.controls[1].controls = [build_computer_row(c, toggle) for c in COMPUTERS]
        page.update()

    def toggle(comp: Computer):
        comp.is_working = not comp.is_working
        refresh()

    page.add(info, ft.Column(controls=[]))
    # TODO: список компьютеров и кнопку изменения состояния.
    refresh()

ft.run(main)