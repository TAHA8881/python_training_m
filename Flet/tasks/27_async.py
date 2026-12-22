# Практика 27 — Асинхронные операции и индикаторы загрузки
# ЗАДАЧА: Имитация обработки заявок
# Откройте соответствующий lessons/27_async.md перед работой.
# TODO помечает места, которые нужно дополнить самостоятельно.
"""
Создайте кнопку «Обработать пакет».
После запуска показывайте ProgressBar и счётчик обработанных заявок из 5.
Между этапами используйте await asyncio.sleep(0.4), не time.sleep.
Пока обработка идёт, запретите повторный запуск; после завершения восстановите кнопку.
"""
import asyncio
import flet as ft


def main(page: ft.Page):
    status = ft.Text("Ожидание")
    progress = ft.ProgressBar(value=0, visible=False)

    async def process(e):
        # TODO: async цикл из пяти шагов, await asyncio.sleep(0.4).
        # TODO: обновляйте прогресс и отправляйте промежуточные изменения через page.update().
        # TODO: отключайте кнопку; finally восстанавливайте её.
        e.control.disabled = True
        e.control.visible = False
        page.update()
        try:
            for i in range(1, 6):
#                print(f"Обрабатывается заявка {i} из 5")
                progress.value = i
                status.value = f"Обработано заявок: {i}/5"
                await asyncio.sleep(0.4)
                page.update()
        finally:
            e.control.visible = True
            e.control.disabled = False
            page.update()        


    start = ft.Button("Обработать пакет", on_click=process)
    page.add(start, progress, status)


if __name__ == "__main__":
    ft.run(main)

"""
        status.visible = True
        status.value = "Операция пока не реализована"
        page.update()
        await asyncio.sleep(0.4)
        status.visible = False
        status.value = "Данные загружены"
"""