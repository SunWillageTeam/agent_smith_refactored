# app/ui/employee_card.py
import asyncio
import random
import json
from datetime import datetime, timedelta
from typing import TYPE_CHECKING
from nicegui import ui, context
from app.services import ai_service, analytics_service
from app.core import prompts
from .state import meeting_tasks, all_employees_flat, employees_dict, analysis_status, analysis_results

if TYPE_CHECKING:
    from nicegui.client import Client

def _get_ceo_data():
    for emp in all_employees_flat:
        if 'генеральный директор' in emp.get('position', '').lower(): return emp
    return None

def _format_task_string(task_data: dict) -> str:
    action = task_data.get('action', 'Задача не распознана')
    resp = task_data.get('responsible_person')
    deadline_human = task_data.get('deadline_human')
    deadline_iso = task_data.get('deadline_iso')
    parts = [f"Задача: {action}"]
    if resp: parts.append(f"Ответственный: {resp}")
    deadline_str = ""
    if deadline_iso and deadline_iso != 'null':
        try:
            formatted_date = datetime.strptime(deadline_iso, '%Y-%m-%d').strftime('%d.%m.%Y')
            deadline_str = f"Срок: до {formatted_date} ({deadline_human})" if deadline_human else f"Срок: до {formatted_date}"
        except (ValueError, TypeError):
            if deadline_human: deadline_str = f"Срок: {deadline_human}"
    elif deadline_human:
        deadline_str = f"Срок: {deadline_human}"
    if deadline_str: parts.append(deadline_str)
    return ". ".join(parts)

def _get_unified_context(employee_data: dict) -> dict:
    context = employee_data.copy()
    context['tasks_in_progress'] = random.randint(3, 8)
    context['tasks_overdue'] = random.randint(0, 2)
    context['rank'] = random.randint(1, 15)
    context['direct_vacancies'] = random.randint(5, 15)
    context['related_vacancies'] = random.randint(20, 50)
    context['applicants'] = random.randint(100, 300)
    base_salary = random.randint(80000, 250000)
    context['current_salary_avg'] = base_salary
    context['market_salary_avg'] = base_salary + random.randint(-15000, 15000)
    context['last_raise_months_ago'] = random.choice([3, 6, 9, 12, 18, 24])
    context['risk_score'] = round(random.uniform(0.1, 0.9), 2)
    context['replaceability_index'] = round(random.uniform(0.2, 0.8), 2)
    return context

def show_employee_card(employee_id: int):
    employee_data = employees_dict.get(employee_id)
    if not employee_data:
        ui.notify(f"Данные для сотрудника с ID {employee_id} не найдены.", type='warning')
        return

    is_ceo = 'генеральный директор' in employee_data.get('position', '').lower()

    with ui.dialog() as dialog, ui.card().style('min-width: 1150px;'):
        if is_ceo:
            with ui.row().classes('w-full no-wrap'):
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
                                async def accept_task_handler():
                                    raw_text = task_input.value
                                    ceo = _get_ceo_data()
                                    participants = [f"{ceo.get('position')} ({ceo.get('full_name')})" ] if ceo else []
                                    if ceo:
                                        reports = [e for e in all_employees_flat if e.get('manager_id') == ceo['id']]
                                        participants.extend([f"{r.get('position')} ({r.get('full_name')})" for r in reports])
                                    loading = ui.notification(message='Обработка AI...', spinner=True, timeout=None)
                                    task_data = await ai_service.get_structured_task(raw_text, "\n".join(participants))
                                    loading.dismiss()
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
                with ui.column().classes('col-5'):
                    with ui.card().classes('w-full h-full'):
                        ui.label('Протокол сессии').classes('text-h6')
                        live_protocol_container = ui.column().classes('w-full gap-1')
                        with live_protocol_container:
                            for i, task in enumerate(meeting_tasks):
                                ui.label(f"{i+1}. {task['formatted_string']}")
        else:
            session_context = _get_unified_context(employee_data)

            def show_market_summary():
                with ui.dialog() as d, ui.card().style('min-width: 600px'):
                    ui.label('Сводка по рынку труда (симуляция)').classes('text-h6')
                    with ui.grid(columns=3).classes('w-full gap-y-sm q-mt-md'):
                        ui.label('Источник').classes('font-bold'); ui.label('Вакансий').classes('font-bold text-center'); ui.label('Соискателей').classes('font-bold text-center')
                        ui.label('HeadHunter'); ui.badge(random.randint(2,6), color='blue').classes('w-full justify-center'); ui.badge(random.randint(50,120), color='green').classes('w-full justify-center')
                        ui.label('SuperJob'); ui.badge(random.randint(1,4), color='blue').classes('w-full justify-center'); ui.badge(random.randint(30,80), color='green').classes('w-full justify-center')
                        ui.label('Работа.ру'); ui.badge(random.randint(0,3), color='blue').classes('w-full justify-center'); ui.badge(random.randint(20,60), color='green').classes('w-full justify-center')
                    ui.button('Закрыть', on_click=d.close).classes('w-full q-mt-md')
                d.open()

            def show_salary_summary():
                with ui.dialog() as d, ui.card().style('min-width: 600px'):
                    ui.label('Сводка по рынку зарплат (симуляция)').classes('text-h6')
                    market_salary = session_context['market_salary_avg']
                    with ui.grid(columns=3).classes('w-full gap-y-sm q-mt-md'):
                        ui.label('Источник').classes('font-bold'); ui.label('Медиана').classes('font-bold text-center'); ui.label('90-й перцентиль').classes('font-bold text-center')
                        ui.label('Habr Карьера'); ui.badge(f"{market_salary-10000:,}".replace(',',' '), color='blue').classes('w-full justify-center'); ui.badge(f"{market_salary+20000:,}".replace(',',' '), color='green').classes('w-full justify-center')
                        ui.label('GetMatch'); ui.badge(f"{market_salary-5000:,}".replace(',',' '), color='blue').classes('w-full justify-center'); ui.badge(f"{market_salary+15000:,}".replace(',',' '), color='green').classes('w-full justify-center')
                    ui.button('Закрыть', on_click=d.close).classes('w-full q-mt-md')
                d.open()

            with ui.row().classes('w-full no-wrap items-start'):
                with ui.column().classes('col-auto items-center text-center q-pa-md'):
                    ui.label('Карточка сотрудника').classes('text-h6 q-mb-md')
                    ui.avatar(f"img:{employee_data.get('photo_url')}" if employee_data.get('photo_url') else 'person', size='100px')
                    ui.label(employee_data.get('full_name', 'N/A')).classes('text-bold text-lg')
                    ui.label(employee_data.get('position', 'N/A')).classes('text-caption text-grey-7')
                    
                    ui.separator().classes('q-my-md')
                    with ui.column().classes('items-start gap-1'):
                        ui.label('Ключевые показатели:').classes('text-weight-medium')
                        rating = employee_data.get('rating', 0.0) or 0.0
                        color = 'positive' if rating >= 4.5 else 'warning' if rating < 4.0 else 'info'
                        with ui.row().classes('items-center'): ui.label('Рейтинг:'); ui.badge(f"{rating}", color=color)
                        with ui.row().classes('items-center'): ui.icon('check_circle', color='positive').tooltip('Выполнено'); ui.label(f"{employee_data.get('tasks_completed', 'N/A')}")
                        with ui.row().classes('items-center'): ui.icon('cancel', color='negative').tooltip('Провалено'); ui.label(f"{employee_data.get('tasks_failed', 'N/A')}")

                    ui.separator().classes('q-my-md')
                    with ui.column().classes('items-start gap-1'):
                        ui.label('Личная эффективность:').classes('text-weight-medium')
                        with ui.row().classes('items-center'): ui.icon('hourglass_top', color='blue').tooltip('В работе'); ui.label(f"{session_context['tasks_in_progress']}")
                        with ui.row().classes('items-center'): ui.icon('error_outline', color='red').tooltip('Просрочено'); ui.label(f"{session_context['tasks_overdue']}")
                        ui.label(f"Место в рейтинге: {session_context['rank']}-е")

                    ui.separator().classes('q-my-md')
                    with ui.column().classes('items-start gap-1'):
                        ui.label('Финансы (симуляция):').classes('text-weight-medium')
                        current_salary, market_salary = session_context['current_salary_avg'], session_context['market_salary_avg']
                        salary_color = 'negative' if current_salary < market_salary * 0.95 else 'positive' if current_salary > market_salary * 1.05 else 'info'
                        ui.label(f"Текущая ЗП: {current_salary:,} руб.".replace(',', ' '))
                        with ui.row().classes('items-center'): ui.label(f"Рынок: {market_salary:,} руб.".replace(',', ' ')).classes(f'text-{salary_color}'); ui.icon('arrow_downward' if salary_color == 'negative' else 'arrow_upward', color=salary_color).classes('q-ml-xs')
                        ui.button('Сводка по ЗП', icon='query_stats', on_click=show_salary_summary).props('flat dense color=primary')

                    ui.separator().classes('q-my-md')
                    with ui.column().classes('items-start gap-1'):
                        ui.label('Анализ рынка труда:').classes('text-weight-medium')
                        ui.label(f"Прямые вакансии: {session_context['direct_vacancies']}")
                        ui.button('Показать сводку', icon='travel_explore', on_click=show_market_summary).props('flat dense color=primary')

                ui.separator().props('vertical').classes('q-mx-md')

                with ui.column().classes('col'):
                    ui.label(f"Чат с агентом по: {employee_data.get('position', 'N/A')}").classes('text-h6 q-mb-md')
                    chat_container_id = f'chat_container_{employee_id}'
                    with ui.column().classes('w-full flex-grow overflow-auto bg-grey-2 p-2 rounded-borders scroll-smooth') as chat_messages:
                        chat_messages.props(f'id="{chat_container_id}"')
                    with ui.row().classes('w-full items-center'):
                        user_input = ui.input(placeholder='Задайте ваш вопрос...').classes('col')
                        send_button = ui.button(icon='send').props('flat round color=primary')

                    with chat_messages:
                        if analysis_status.get(employee_id) == 'ready':
                            result_text = analysis_results.pop(employee_id, "Результат анализа не найден.")
                            with ui.chat_message(name='Агент Смит (Анализ)', sent=False):
                                ui.markdown(result_text)
                            analysis_status[employee_id] = 'idle'
                        else:
                            ui.chat_message(text=f"Анализирую профиль: {employee_data.get('full_name')}. Что вас интересует?", name='Агент Смит', sent=False)

                    async def handle_send_message():
                        query = user_input.value.strip()
                        if not query: return
                        user_input.value = ''
                        with chat_messages: ui.chat_message(text=query, name='Вы', sent=True)
                        
                        loading = ui.notification(message='Анализирую...', spinner=True, timeout=None, position='bottom-right')
                        response_text = await analytics_service.get_chat_response(query, session_context)
                        loading.dismiss()

                        with chat_messages:
                            with ui.chat_message(name='Агент Смит', sent=False):
                                ui.markdown(response_text)
                        await ui.run_javascript(f'document.getElementById("{chat_container_id}").scrollTop = document.getElementById("{chat_container_id}").scrollHeight')

                    send_button.on('click', handle_send_message)
                    user_input.on('keydown.enter', handle_send_message)
                    
                    ui.label('Предиктивный анализ:').classes('text-weight-medium q-mt-lg')

                    async def run_background_analysis(client_context: 'Client'):
                        with client_context:
                            ui.notify(f"Запущен глубокий анализ для {employee_data.get('full_name')}...")
                        
                        analysis_status[employee_id] = 'pending'
                        
                        query = "Полный аналитический отчет по сотруднику, включая сильные/слабые стороны и риски."
                        result = await analytics_service.get_chat_response(query, session_context)
                        
                        analysis_results[employee_id] = result
                        analysis_status[employee_id] = 'ready'

                        with client_context:
                            ui.notify(f"Анализ для {employee_data.get('full_name')} готов!", type='positive')

                    def on_risk_button_click():
                        """Захватывает контекст и запускает фоновую задачу."""
                        client_context = context.client
                        dialog.close()
                        async def delayed_start():
                            await asyncio.sleep(0.1)
                            asyncio.create_task(run_background_analysis(client_context))
                        
                        asyncio.create_task(delayed_start())

                    risk_button = ui.button('Запустить полный анализ', icon='analytics', on_click=on_risk_button_click).props('flat dense color=primary')
        dialog.open()