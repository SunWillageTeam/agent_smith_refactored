# app/ui/main_page.py
from nicegui import ui
from . import employee_card, state

@ui.page('/')
def build_main_page():
    ui.add_head_html('<style>.nicegui-content { padding: 15px; }</style>')
    ui.label('Интерактивная оргструктура компании').classes('text-h4 text-grey-8')
    ui.label('Кликните на сотрудника для просмотра информации').classes('text-subtitle-1 text-grey-6')
    ui.separator()
    ui.link('Перейти к витрине совещания', '/meeting').classes('text-lg q-my-md')
    ui.link('Перейти к карте ДЦ', '/map').classes('text-lg q-my-md')

    def handle_employee_select(e):
        selected_id = e.value
        if not selected_id: return
        employee_card.show_employee_card(selected_id)

    if state.all_employees_flat:
        # ---> НАЧАЛО ИЗМЕНЕНИЙ В ДЕРЕВЕ <---
        tree = ui.tree(
            state.employee_tree_data,
            node_key='id',
            label_key='tree_label',
            children_key='children',
            on_select=handle_employee_select
        )
        
        # Используем слоты для добавления индикаторов
        with tree.add_slot('default-header', """
            <div class="row items-center">
                <span v-if="props.node.analysis_status === 'pending'">
                    <q-spinner-dots color="amber" size="1.2em" class="q-mr-sm" />
                </span>
                <span v-if="props.node.analysis_status === 'ready'">
                    <q-icon name="check_circle" color="blue" size="1.2em" class="q-mr-sm" />
                </span>
                <div>{{ props.node.tree_label }}</div>
            </div>
        """):
            pass

        def update_tree_indicators():
            """Проверяет статусы и добавляет их в данные дерева для отображения."""
            for employee in state.all_employees_flat:
                status = state.analysis_status.get(employee['id'])
                if status:
                    # NiceGUI отреагирует на изменение словаря и обновит узел
                    employee['analysis_status'] = status
            tree.update()

        # Запускаем таймер, который обновляет индикаторы каждые 2 секунды
        ui.timer(2.0, update_tree_indicators, once=False)
        # ---> КОНЕЦ ИЗМЕНЕНИЙ В ДЕРЕВЕ <---
    else:
        ui.label('Не удалось загрузить структуру сотрудников.').classes('text-negative')
