# Практика 23 — Повторно используемые UI-компоненты
# ЗАДАЧА: Переиспользуемая карточка заявки
# Откройте соответствующий lessons/23_reuse.md перед работой.
# TODO помечает места, которые нужно дополнить самостоятельно.
"""
Создайте функцию build_ticket_card(ticket, on_details) для карточки заявки.
Сформируйте минимум 4 заявки с id, темой, статусом.
По кнопке внутри карточки вызывайте переданный callback с id.
Убедитесь, что разные карточки открывают разные id.
"""

import flet as ft

TICKETS = [
    {"id": 1, "title": "Не включается ПК", "status": "Новая"},
    {"id": 2, "title": "Нет сети", "status": "В работе"},
    {"id": 3, "title": "Замена SSD", "status": "Новая"},
    {"id": 4, "title": "Монитор", "status": "Готово"},
]


def build_ticket_card(ticket: dict, on_details):
    # TODO: оформите карточку и вызовите on_details(ticket["id"]).
    return ft.Card(content=ft.Container(padding=12, content=ft.Row(
        controls=[
            ft.Text(ticket["title"]),
            ft.Text(f"Статус: {ticket['status']}"),
            ft.Button(content="Подробнее", on_click=lambda e, tid=ticket["id"]: on_details(tid))
        ]
    )))


def main(page: ft.Page):
    chosen = ft.Text("Выберите заявку")

    def show_details(ticket_id: int):
        chosen.value = f"Заявка №{ticket_id}"
        page.update()

    page.add(chosen, ft.Column(controls=[
        build_ticket_card(ticket, show_details) for ticket in TICKETS
    ]))


if __name__ == "__main__":
    ft.run(main)