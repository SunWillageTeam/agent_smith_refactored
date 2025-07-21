# app/ui/state.py
from app.services import employee_service

# --- Данные, которые загружаются один раз ---
all_employees_flat = employee_service.get_all_employees()
employees_dict = {emp['id']: emp for emp in all_employees_flat}

# ---> ИСПРАВЛЕНИЕ: Создаем древовидную структуру здесь <---
employee_tree_data = employee_service.build_employee_tree(all_employees_flat)


# --- Состояние, которое меняется в ходе сессии ---
meeting_tasks = []

# --- Состояние для асинхронного анализа ---
analysis_status = {}
analysis_results = {}
