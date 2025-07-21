# app/ui/meeting_page.py
import random
from nicegui import ui
from .state import all_employees_flat, meeting_tasks # Импортируем из state
from app.services import pdf_service # Импортируем PDF сервис

@ui.page('/meeting')
def build_meeting_page():
    ui.label('Витрина Диспетчерского Совещания').classes('text-h4 q-mb-md')

    # --- Блок участников (без изменений) ---
    participants_data = []
    if all_employees_flat:
        ceo_list = [e for e in all_employees_flat if 'генеральный директор' in e.get('position', '').lower()]
        if ceo_list:
            ceo = ceo_list[0]
            participants_data.append({'role': ceo.get('position'), 'fio': ceo.get('full_name'), 'id': ceo['id']})
            direct_reports = [e for e in all_employees_flat if e.get('manager_id') == ceo['id']]
            for report in direct_reports:
                participants_data.append({'role': report.get('position'), 'fio': report.get('full_name'), 'id': report['id']})
    if not participants_data:
        participants_data.append({'role': 'Руководство не найдено', 'fio': '-', 'id': 'error'})
    for row in participants_data:
        row['attendance_str'] = f"{random.uniform(0.9, 1.0):.0%}"
    columns = [
        {'name': 'role', 'label': 'Роль', 'field': 'role', 'align': 'left'},
        {'name': 'fio', 'label': 'ФИО', 'field': 'fio', 'align': 'left'},
        {'name': 'attendance', 'label': 'Посещаемость', 'field': 'attendance_str'}
    ]
    ui.table(columns=columns, rows=participants_data, row_key='id').classes('w-full')

    ui.separator().classes('q-my-lg')

    # --- Блок задач (ЗАМЕНЯЕМ НА "ЖИВОЙ") ---
    ui.label('Итоги совещания').classes('text-h5')
    with ui.card().classes('w-full'):
        ui.label('Поставленные задачи:').classes('text-weight-medium')
        
        # Контейнер, который мы будем обновлять
        tasks_container = ui.column().classes('gap-2')

        def update_tasks_view():
            """Перерисовывает список задач, если он изменился."""
            tasks_container.clear()
            with tasks_container:
                if not meeting_tasks:
                    ui.label('Задачи еще не поставлены.').classes('text-grey')
                else:
                    for i, task in enumerate(meeting_tasks):
                        ui.label(f"{i+1}. {task.get('formatted_string', 'Ошибка форматирования')}")
        
        # Запускаем таймер, который раз в секунду проверяет и обновляет вид
        ui.timer(1.0, update_tasks_view, once=False)

    # --- Блок кнопок (ДОБАВЛЯЕМ ЛОГИКУ PDF) ---
    with ui.row().classes('w-full q-mt-md gap-4 items-center'):
        def handle_print_protocol():
            if not meeting_tasks:
                ui.notify('Нет задач для протокола.', type='warning'); return
            
            try:
                # Используем try-except для отлова ошибок генерации
                filepath = pdf_service.create_protocol(meeting_tasks, participants_data)
                ui.notify(f"Протокол сгенерирован: {filepath}", type='positive')
                # Предлагаем скачать файл
                ui.download(filepath)
            except Exception as e:
                ui.notify(f"Ошибка при создании PDF: {e}", type='negative', multi_line=True)

        ui.button('Создать протокол (PDF)', icon='picture_as_pdf', on_click=handle_print_protocol)
        checkbox = ui.checkbox('Подписи собраны')
        send_button = ui.button('Утвердить и отправить', icon='send', on_click=lambda: ui.notify('Отправка в Битрикс24 (симуляция)...'))
        send_button.bind_enabled_from(checkbox, 'value')

