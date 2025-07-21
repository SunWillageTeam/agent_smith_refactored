# app/ui/employee_card.py
import random
from datetime import datetime
from nicegui import ui
from app.services import ai_service
from . import state

def _get_ceo_data():
    """Находит CEO в списке сотрудников из state."""
    for emp in state.all_employees_flat:
        if 'генеральный директор' in emp.get('position', '').lower():
            return emp
    return None

# ---> НАЧАЛО ЗАМЕНЫ ФУНКЦИИ ФОРМАТИРОВАНИЯ <---
def _format_task_string(task_data: dict) -> str:
    """Форматирует данные от AI в красивую строку, включая дату."""
    action = task_data.get('action', 'Задача не распознана')
    resp = task_data.get('responsible_person')
    deadline_human = task_data.get('deadline_human')
    deadline_iso = task_data.get('deadline_iso')

    parts = [f"Задача: {action}"]
    if resp:
        parts.append(f"Ответственный: {resp}")

    deadline_str = ""
    if deadline_iso and deadline_iso != 'null':
        try:
            # Преобразуем YYYY-MM-DD в dd.mm.YYYY
            formatted_date = datetime.strptime(deadline_iso, '%Y-%m-%d').strftime('%d.%m.%Y')
            if deadline_human:
                deadline_str = f"Срок: до {formatted_date} ({deadline_human})"
            else:
                deadline_str = f"Срок: до {formatted_date}"
        except (ValueError, TypeError):
            # Если дата в ISO некорректна, используем только human-readable
            if deadline_human:
                deadline_str = f"Срок: {deadline_human}"
    elif deadline_human:
        deadline_str = f"Срок: {deadline_human}"

    if deadline_str:
        parts.append(deadline_str)

    return ". ".join(parts)
# ---> КОНЕЦ ЗАМЕНЫ <---

def show_employee_card(employee_id: int, meeting_tasks: list):
    """
    Отображает диалог с карточкой сотрудника.
    - meeting_tasks: список текущих задач, который будет изменяться.
    """
    employee_data = state.employees_dict.get(employee_id)
    if not employee_data:
        ui.notify(f"Данные для сотрудника с ID {employee_id} не найдены.", type='warning')
        return

    is_ceo = 'генеральный директор' in employee_data.get('position', '').lower()

    with ui.dialog() as dialog, ui.card().style('min-width: 900px;'):
        if is_ceo:
            # --- ИНТЕРФЕЙС ДЛЯ CEO (ПОСТАНОВКА ЗАДАЧ) ---
            with ui.row().classes('w-full no-wrap'):
                # Левая панель: Инструменты
                with ui.column().classes('col-7'):
                    ui.label(f"Панель управления: {employee_data['full_name']}").classes('text-h5')
                    ui.label('Постановка задач голосом').classes('text-h6 q-mt-md')
                    tasks_to_approve_container = ui.column().classes('w-full gap-2')

                    def handle_transcription(e):
                        text = e.args.get('detail', '')
                        if not text or not text.strip(): return
                        with tasks_to_approve_container:
                            with ui.card().classes('w-full bg-blue-1') as card_container:
                                ui.label('Задача на утверждение:').classes('text-weight-medium')
                                task_input = ui.input(value=text).props('filled').classes('w-full')
                                
                                # --- НАЧАЛО ИСПРАВЛЕНИЙ ---
                                async def accept_task_handler():
                                    raw_text = task_input.value
                                    ceo = _get_ceo_data()
                                    participants = [f"{ceo.get('position')} ({ceo.get('full_name')})"] if ceo else []
                                    if ceo:
                                        reports = [e for e in state.all_employees_flat if e.get('manager_id') == ceo['id']]
                                        participants.extend([f"{r.get('position')} ({r.get('full_name')})" for r in reports])
                                    
                                    # Правильно создаем уведомление и ждем его
                                    loading = ui.notification(message='Обработка AI...', spinner=True, timeout=None)
                                    
                                    # Правильно вызываем асинхронный сервис
                                    task_data = await ai_service.get_structured_task(raw_text, "\n".join(participants))
                                    
                                    loading.dismiss() # Теперь 'loading' точно не None

                                    if 'error' in task_data:
                                        ui.notify(f"Ошибка AI: {task_data['error']}", type='negative', multi_line=True)
                                        formatted_string = raw_text
                                    else:
                                        formatted_string = _format_task_string(task_data)
                                        ui.notify("Задача обработана и добавлена.", type='positive')

                                    meeting_tasks.append({'raw_text': raw_text, 'structured': task_data, 'formatted_string': formatted_string})
                                    card_container.delete()
                                    live_protocol_container.clear()
                                    with live_protocol_container:
                                        for i, task in enumerate(meeting_tasks):
                                            ui.label(f"{i+1}. {task['formatted_string']}")
                                # --- КОНЕЦ ИСПРАВЛЕНИЙ ---

                                with ui.row().classes('w-full justify-end gap-2 q-mt-sm'):
                                    ui.button('Принять', on_click=accept_task_handler, color='primary')
                                    ui.button('Отклонить', on_click=card_container.delete, color='negative')

                    mic_button = ui.button(icon='mic', on_click=lambda: ui.run_javascript(f'''
                        const r = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
                        r.lang = 'ru-RU';
                        r.onresult = (e) => {{ document.getElementById('c{mic_button.id}').dispatchEvent(new CustomEvent('transcription', {{ detail: e.results[0][0].transcript }})); }};
                        r.start();
                    ''')).props('round color=primary')
                    mic_button.on('transcription', handle_transcription)

                # Правая панель: Протокол
                with ui.column().classes('col-5'):
                    with ui.card().classes('w-full h-full'):
                        ui.label('Протокол сессии').classes('text-h6')
                        live_protocol_container = ui.column().classes('w-full gap-1')
                        with live_protocol_container:
                            for i, task in enumerate(meeting_tasks):
                                ui.label(f"{i+1}. {task['formatted_string']}")
        else:
            # --- ИНТЕРФЕЙС ДЛЯ ОБЫЧНОГО СОТРУДНИКА (ЧАТ) ---
            ui.label(f"Карточка сотрудника: {employee_data.get('full_name', 'N/A')}").classes('text-h5')
            ui.label("Чат с AI-ассистентом (в разработке)...").classes('text-grey')
            # Здесь будет логика чата, как в старом проекте, но пока заглушка

    dialog.open()

