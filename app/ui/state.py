# app/ui/state.py
from app.services import employee_service

# --- Глобальное состояние UI ---

# Эти данные загружаются один раз и используются на всех страницах
all_employees_flat = employee_service.get_all_employees()
employees_dict = {emp['id']: emp for emp in all_employees_flat}
employee_tree_data = employee_service.build_employee_tree(all_employees_flat)

# Список задач, который будет наполняться во время сессии
meeting_tasks = []
