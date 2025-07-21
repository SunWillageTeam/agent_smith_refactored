# app/ui/main_page.py
from nicegui import ui
# Удаляем прямой импорт сервиса, т.к. данные теперь в state
from . import employee_card
from . import state  # Импортируем новое состояние

# --- Определение страницы ---
@ui.page('/')
def build_main_page():
    """Строит главную страницу с оргструктурой."""
    ui.add_head_html('<style>.nicegui-content { padding: 15px; }</style>')

    ui.label('Интерактивная оргструктура компании').classes('text-h4 text-grey-8')
    ui.label('Кликните на сотрудника для просмотра информации').classes('text-subtitle-1 text-grey-6')
    ui.separator()

    # Ссылки на другие страницы
    ui.link('Перейти к витрине совещания', '/meeting').classes('text-lg q-my-md')
    ui.link('Перейти к карте ДЦ', '/map').classes('text-lg q-my-md')

    def handle_employee_select(e):
        """Обработчик клика по дереву."""
        selected_id = e.value
        if not selected_id:
            return
        # Вызываем карточку, передавая ей список задач из общего состояния
        employee_card.show_employee_card(selected_id, state.meeting_tasks)

    # --- Отображение дерева ---
    # Используем данные из state
    if state.employee_tree_data:
        ui.tree(
            state.employee_tree_data,
            node_key='id',
            label_key='tree_label',
            children_key='children',
            on_select=handle_employee_select
        ).classes('w-full')
    else:
        ui.label('Не удалось загрузить структуру сотрудников.').classes('text-negative')
        ui.label('Проверьте подключение к БД и логи в консоли.').classes('text-grey')