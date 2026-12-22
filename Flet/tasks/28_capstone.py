# Практика 28 — Итоговый проект: система заявок на ремонт ПК
# ЗАДАЧА: сервис-деск колледжа с Flet и PostgreSQL.
# Перед началом: lessons/28_capstone.md и db/README.md.
# TODO помечает операции, которые предстоит реализовать самостоятельно.
"""
Реализуйте создание заявки: проблема, кабинет, статус, уникальный id.
Добавьте фильтры по тексту и статусу, сортировку по id.
Разместите список и отдельный экран/маршрут подробностей; добавьте редактирование статуса.
Добавьте подтверждение удаления, SQL-операции INSERT, SELECT, UPDATE, DELETE в PostgreSQL и восстановление данных после перезапуска.
Проверьте адаптивность, пустые состояния и обработку ошибочного ввода.
"""

"""Стартовый каркас: UI запускается, а SQL/CRUD и маршруты дописывает студент."""
from dataclasses import dataclass
from datetime import datetime
import os
from pathlib import Path

import flet as ft
import psycopg
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
DATABASE_URL = os.getenv("DATABASE_URL")
STATUSES = ("Новая", "В работе", "Закрыта")


@dataclass
class Ticket:
    id: int
    title: str
    room: str
    status: str = "Новая"
    created_at: datetime | None = None


def open_connection():
    if not DATABASE_URL:
        raise RuntimeError("Настройте DATABASE_URL в файле .env (см. db/README.md)")
    return psycopg.connect(DATABASE_URL, connect_timeout=5)


def initialize_db() -> None:
    # TODO: создайте таблицу tickets в PostgreSQL:
    # id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    # title TEXT NOT NULL, room VARCHAR(20) NOT NULL,
    # status TEXT NOT NULL DEFAULT 'Новая', created_at TIMESTAMPTZ DEFAULT now().
    # Добавьте CHECK, ограничивающий возможные значения status.
    with open_connection() as conn, conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                title TEXT NOT NULL CHECK (length(trim(title)) > 0),
                room VARCHAR(20) NOT NULL CHECK (length(trim(room)) > 0),
                status TEXT NOT NULL DEFAULT 'Новая'
                    CHECK (status IN ('Новая', 'В работе', 'Закрыта')),
                created_at TIMESTAMPTZ DEFAULT now()
            )
        """)
        conn.commit()


def load_tickets() -> list[Ticket]:
    # TODO: SELECT id, title, room, status, created_at FROM tickets ORDER BY id.
    # Преобразуйте строки из cur.fetchall() в список объектов Ticket.
    with open_connection() as conn, conn.cursor() as cur:
        cur.execute("SELECT id, title, room, status, created_at FROM tickets ORDER BY id")
        return [
            Ticket(id=row[0], title=row[1], room=row[2], status=row[3], created_at=row[4])
            for row in cur.fetchall()
        ]

def insert_ticket(title: str, room: str) -> int | None:
    # TODO: INSERT ... VALUES (%s, %s) RETURNING id.
    # Верните созданный id; если нужна проверка полей, выполните её до INSERT.
    title, room = title.strip(), room.strip()
    if not title or not room:
        return None
    with open_connection() as conn, conn.cursor() as cur:
        cur.execute(
            "INSERT INTO tickets (title, room) VALUES (%s, %s) RETURNING id",
            (title, room),
        )
        new_id = cur.fetchone()[0]
        conn.commit()
        return new_id


def update_ticket_status(ticket_id: int, new_status: str) -> None:
    # TODO: UPDATE ... WHERE id = %s; проверьте значение new_status.
    if new_status not in STATUSES:
        raise ValueError("Недопустимый статус")
    with open_connection() as conn, conn.cursor() as cur:
        cur.execute("UPDATE tickets SET status = %s WHERE id = %s", (new_status, ticket_id))
        conn.commit()


def delete_ticket(ticket_id: int) -> None:
    # TODO: DELETE ... WHERE id = %s; покажите подтверждение в UI.
    with open_connection() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM tickets WHERE id = %s", (ticket_id,))
        conn.commit()


def main(page: ft.Page) -> None:
    page.title = "Сервис-деск колледжа — PostgreSQL"
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.INDIGO)
    error = ft.Text(color=ft.Colors.RED)
    tickets: list[Ticket] = []
    try:
        initialize_db()
        tickets = load_tickets()
    except (psycopg.Error, RuntimeError) as exc:
        error.value = f"Нет доступа к PostgreSQL: {exc}"

    title = ft.TextField(label="Описание проблемы")
    room = ft.TextField(label="Кабинет")
    search = ft.TextField(label="Поиск")
    listing = ft.Column(spacing=8)
    info = ft.Text()

    status_filter = ft.Dropdown(
        label="Статус",
        options=[ft.dropdown.Option("Все")] + [ft.dropdown.Option(s) for s in STATUSES],
        value="Все",
    )

    def refresh() -> None:
        nonlocal tickets
        try:
            tickets = load_tickets()
        except (psycopg.Error, RuntimeError) as exc:
            error.value = f"Ошибка БД: {exc}"
        render()

    def render(e=None) -> None:
        # TODO: добавьте поиск, фильтр статуса, сортировку и пустое состояние.
        # TODO: кнопки перехода к деталям и удаления с подтверждением.
        q, st = (search.value or "").strip().lower(), status_filter.value or "Все"
        rows = sorted(
            [t for t in tickets
             if (q in t.title.lower() or q in t.room.lower())
             and (st == "Все" or t.status == st)],
            key=lambda t: t.id,
        )

        listing.controls = [
            ft.Card(content=ft.Container(padding=10, content=ft.Row([
                ft.Text(f"#{t.id} {t.title} — {t.room} — {t.status}", expand=True),
                ft.IconButton(ft.Icons.DELETE, on_click=lambda e, i=t.id: confirm_delete(i)),
            ])))
            for t in rows
        ] or [ft.Text("Заявок нет" if tickets else "Ничего не найдено")]
        info.value = f"Показано: {len(rows)} из {len(tickets)}"
        page.update()

    def create_ticket(e) -> None:
        # TODO: проверьте форму, вызовите insert_ticket(title.value, room.value),
        # перечитайте записи из PostgreSQL и перерисуйте список.
        # Не храните изменения только в локальном списке tickets.
        if not title.value.strip() or not room.value.strip():
            error.value = "Заполните описание и кабинет"
            page.update()
            return
        error.value = ""
        try:
            insert_ticket(title.value, room.value)
        except psycopg.Error as exc:
            error.value = f"Ошибка сохранения: {exc}"
        title.value = room.value = ""
        refresh()



    def confirm_delete(i: int) -> None:
        dlg = ft.AlertDialog(
            modal=True,
            title=ft.Text(f"Удалить заявку {i}?"),
            actions=[
                ft.TextButton("Удалить", on_click=lambda e: (page.pop_dialog(), delete_ticket(i), refresh())),
                ft.TextButton("Отмена", on_click=lambda e: page.pop_dialog()),
            ],
        )
        page.show_dialog(dlg)

    search.on_change = render
    render()
    page.add(ft.Column(controls=[
        ft.Text("Заявки", size=28, weight=ft.FontWeight.BOLD),
        error, title, room,
        ft.Button("Новая заявка", on_click=create_ticket),
        search, info, listing,
    ], scroll=ft.ScrollMode.AUTO))
    # TODO: добавьте View для списка, формы и деталей; реализуйте редактирование статуса.


if __name__ == "__main__":
    ft.run(main)
