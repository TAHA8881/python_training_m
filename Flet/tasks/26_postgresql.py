# Практика 26 — PostgreSQL + Flet: хранение данных
# ЗАДАЧА: учёт кабинетов колледжа (не повторяет демонстрацию про заметки).
# Перед работой прочитайте lessons/26_postgresql.md и настройте .env.
"""
Создайте таблицу rooms с полями id, number, seats: автоинкрементный первичный ключ, уникальный номер кабинета, число мест больше нуля.
Добавьте кабинет через форму Flet (номер и количество мест), применяя SQL INSERT и параметры %s.
Прочитайте данные через SELECT id, number, seats FROM rooms ORDER BY id, выведите каждый кабинет отдельной строкой/карточкой.
Добавьте удаление кабинета по его id через DELETE ... WHERE id = %s и обновление списка.
Проверьте пустой ввод, отрицательное/нецелое число мест, повторный номер кабинета и недоступность PostgreSQL.
"""
"""Запускаемая заготовка: заполните TODO, чтобы подключить PostgreSQL."""

import os
from pathlib import Path
import flet as ft
import psycopg
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
DATABASE_URL = os.getenv("DATABASE_URL")


def open_connection():
    """Подключение для каждой короткой операции. Транзакция завершится при выходе из with."""
    if not DATABASE_URL:
        raise RuntimeError("Нет DATABASE_URL. Скопируйте .env.example в .env и настройте PostgreSQL")
    return psycopg.connect(DATABASE_URL, connect_timeout=5)


def initialize_db() -> None:
    # TODO: через with open_connection() as conn создайте таблицу rooms.
    # Поля: id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    # number VARCHAR(20) NOT NULL UNIQUE, seats INTEGER NOT NULL CHECK (seats > 0).
    with open_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS rooms (
                    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    number VARCHAR(20) NOT NULL UNIQUE,
                    seats INTEGER NOT NULL CHECK (seats > 0)
                )
            """)


def load_rooms() -> list[tuple[int, str, int]]:
    # TODO: подключитесь к БД, выполните SELECT id, number, seats FROM rooms ORDER BY id.
    # Верните список строк результата. Для этого используйте cur.fetchall().
    with open_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, number, seats FROM rooms ORDER BY id")
            return cur.fetchall()


def main(page: ft.Page) -> None:
    page.title = "Кабинеты колледжа — PostgreSQL"
    number = ft.TextField(label="Номер кабинета")
    seats = ft.TextField(label="Количество мест")
    listing = ft.Column(spacing=6)
    status = ft.Text()

    def refresh() -> None:
        try:
            records = load_rooms()
        except (psycopg.Error, RuntimeError) as exc:
            status.value = f"Не удалось прочитать данные: {exc}"
            records = []
        listing.controls = [ft.Row(
                controls=[
                    ft.Text(f"#{rid}: каб. {room}, мест: {count}", expand=True),
                    ft.IconButton(
                        icon=ft.Icons.DELETE,
                        tooltip=f"Удалить кабинет {room}",
                        on_click=lambda e, room_id=rid: remove_room(room_id),
                    ),
                ],
            )
            for rid, room, count in records
        ]
        page.update()

    def add_room(e) -> None:
        # TODO: проверьте номер и число мест (целое > 0).
        # TODO: выполните INSERT с параметрами %s, затем вызовите refresh().
        # TODO: покажите ошибку для повторного номера и временного сбоя БД.
        # TODO: добавьте кнопку удаления каждого кабинета по id с SQL DELETE.
        room_number = number.value.strip()
        seats_text = seats.value.strip() if seats.value else ""

        if not room_number or not seats_text:
            status.value = "Заполните оба поля: номер и количество мест."
            page.update()
            return

        try:
            seats_value = int(seats_text)
        except ValueError:
            status.value = "Количество мест должно быть целым числом."
            page.update()
            return

        if seats_value <= 0:
            status.value = "Количество мест должно быть больше нуля."
            page.update()
            return

        try:
            with open_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO rooms (number, seats) VALUES (%s, %s)",
                        (room_number, seats_value),
                    )
        except psycopg.errors.UniqueViolation:
            status.value = f"Кабинет с номером {room_number} уже существует."
            page.update()
            return
        except (psycopg.Error, RuntimeError) as exc:
            status.value = f"Ошибка базы данных: {exc}"
            page.update()
            return

        status.value = f"Кабинет {room_number} добавлен."
        number.value = ""
        seats.value = ""
        refresh()

    def remove_room(room_id: int) -> None:
        try:
            with open_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("DELETE FROM rooms WHERE id = %s", (room_id,))
        except (psycopg.Error, RuntimeError) as exc:
            status.value = f"Не удалось удалить кабинет: {exc}"
            page.update()
            return
        status.value = "Кабинет удалён."
        refresh()

    try:
        initialize_db()
        refresh()
    except (psycopg.Error, RuntimeError) as exc:
        status.value = f"Нет соединения с PostgreSQL: {exc}"


    page.add(
        ft.Text("Учёт кабинетов", size=24, weight=ft.FontWeight.BOLD),
        number, seats, ft.Button("Добавить кабинет", on_click=add_room),
        status, listing,
    )


if __name__ == "__main__":
    ft.run(main)
'''
import os
from pathlib import Path
import flet as ft
import psycopg
from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parents[1] / ".env")  # пример запускается из корня курса
DATABASE_URL = os.getenv("DATABASE_URL")


def list_notes():
    with psycopg.connect(DATABASE_URL, connect_timeout=5) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS demo_notes (
                    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                    body TEXT NOT NULL
                )
            """)
            cur.execute("INSERT INTO demo_notes (body) VALUES (%s)", ("Встреча в 10:00",))
            cur.execute("SELECT id, body FROM demo_notes ORDER BY id DESC LIMIT 10")
            return cur.fetchall()


def main(page: ft.Page):
    page.title = "Заметки из PostgreSQL"
    try:
        notes = list_notes()
    except (psycopg.Error, TypeError, ValueError) as exc:
        page.add(ft.Text(f"Ошибка подключения к базе: {exc}"))
        return
    page.add(ft.Column(controls=[ft.Text(f"{rid}: {body}") for rid, body in notes]))


ft.run(main)
'''