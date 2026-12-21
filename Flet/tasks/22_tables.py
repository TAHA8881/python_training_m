# Практика 22 — DataTable: табличные данные и сортировка
# ЗАДАЧА: Табель посещаемости
# Откройте соответствующий lessons/22_tables.md перед работой.
# TODO помечает места, которые нужно дополнить самостоятельно.

'''
Сформируйте таблицу минимум на 5 студентов с колонками «Студент», «Пропуски», «Средний балл».
Сделайте значения числами в модели, а не только строками.
Реализуйте сортировку по пропускам (возрастание/убывание).
Разместите таблицу с горизонтальной прокруткой.
'''

import flet as ft

STUDENTS = [
    {"name": "Анна", "absences": 1, "grade": 4.8},
    {"name": "Борис", "absences": 5, "grade": 3.9},
    {"name": "Вера", "absences": 0, "grade": 5.0},
    {"name": "Виталий", "absences": 4, "grade": 3.2},
    {"name": "Григорий", "absences": 3, "grade": 5.0},
]

KEYS = ["name", "absences", "grade"]

def main(page: ft.Page):
    def make_rows(students):
        return [
            ft.DataRow(cells=[
                ft.DataCell(ft.Text(s["name"])),
                ft.DataCell(ft.Text(str(s["absences"]))),
                ft.DataCell(ft.Text(str(s["grade"]))),
            ])
            for s in students
        ]

    def on_sort(e: ft.DataColumnSortEvent):
        # e.column_index — какой столбец кликнули, e.ascending — направление
        key = KEYS[e.column_index]
        sorted_students = sorted(STUDENTS, key=lambda s: s[key],
                                 reverse=not e.ascending)
        table.rows = make_rows(sorted_students)
        table.sort_column_index = e.column_index
        table.sort_ascending = e.ascending
        page.update()

    table = ft.DataTable(
        columns=[
            ft.DataColumn(label=ft.Text("Студент"), on_sort=on_sort),
            ft.DataColumn(label=ft.Text("Пропуски"), on_sort=on_sort),
            ft.DataColumn(label=ft.Text("Средний балл"), on_sort=on_sort),
        ],
        sort_column_index=1,   # изначально сортируем по «Пропускам»
        sort_ascending=True,
        rows=make_rows(STUDENTS),
    )

    page.add(ft.Row(scroll=ft.ScrollMode.AUTO, controls=[table]))

if __name__ == "__main__":
    ft.run(main)

