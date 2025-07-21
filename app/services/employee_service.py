# app/services/employee_service.py
import pandas as pd
from app.core.database import engine # Импортируем наш готовый 'engine'

def get_all_employees():
    """
    Загружает всех активных сотрудников из БД и подготавливает их.
    Возвращает плоский список словарей.
    """
    if engine is None:
        print("❌ Ошибка в employee_service: нет подключения к БД.")
        return []

    try:
        query = """
        SELECT id, full_name, position, manager_id, photo_url, rating,
               tasks_completed, tasks_failed, meeting_attendance
        FROM dim_employees
        WHERE status = 'active'
        ORDER BY id
        """
        df = pd.read_sql(query, engine)
        df['manager_id'] = df['manager_id'].astype('Int64')

        # Создаем поле 'tree_label' для отображения в дереве
        def create_tree_label(row):
            base_label = row.get('full_name', '')
            position = row.get('position', '')
            rating = row.get('rating')

            if base_label and position and base_label.strip().lower() != position.strip().lower():
                base_label = f"{base_label} ({position})"
            else:
                base_label = base_label or position or "Неизвестный сотрудник"

            if rating is not None and pd.notna(rating):
                return f"⭐ {rating} | {base_label}"
            return base_label

        df['tree_label'] = df.apply(create_tree_label, axis=1)

        return df.to_dict('records')

    except Exception as e:
        print(f"❌ Ошибка при загрузке данных сотрудников: {e}")
        return []

def build_employee_tree(flat_employees_list: list):
    """
    Преобразует плоский список сотрудников в иерархическую структуру (дерево).
    """
    if not flat_employees_list:
        return []

    nodes_by_id = {employee['id']: employee for employee in flat_employees_list}
    tree_roots = []

    for employee in flat_employees_list:
        manager_id = employee.get('manager_id')

        if pd.isna(manager_id) or manager_id is None:
            tree_roots.append(employee)
        else:
            manager = nodes_by_id.get(manager_id)
            if manager:
                if 'children' not in manager:
                    manager['children'] = []
                manager['children'].append(employee)
            else:
                # Если руководитель не найден, делаем сотрудника корневым элементом
                tree_roots.append(employee)

    return tree_roots