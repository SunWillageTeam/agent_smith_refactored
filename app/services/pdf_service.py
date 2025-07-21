# app/services/pdf_service.py
import os
from fpdf import FPDF
from datetime import datetime

# Определяем пути относительно текущего файла
script_dir = os.path.dirname(__file__)
# Путь к папке проекта (agent_smith_refactored)
project_root = os.path.abspath(os.path.join(script_dir, '..', '..'))
font_dir = os.path.join(project_root, 'assets', 'fonts')
font_regular_path = os.path.join(font_dir, 'RobotoSlab-Regular.ttf')
font_bold_path = os.path.join(font_dir, 'RobotoSlab-Bold.ttf')
output_dir = os.path.join(project_root, 'generated_protocols')


class PDFProtocol(FPDF):
    # --- ВСЕ ЭТИ МЕТОДЫ ДОЛЖНЫ БЫТЬ ВНУТРИ КЛАССА С ОДИНАКОВЫМ ОТСТУПОМ ---
    def header(self):
        self.set_font('Roboto', 'B', 12)
        self.cell(0, 10, 'ГК "Сокол Моторс"', 0, 1, 'C')
        self.set_font('Roboto', '', 10)
        self.cell(0, 10, 'ПРОТОКОЛ ДИСПЕТЧЕРСКОГО СОВЕЩАНИЯ', 0, 1, 'C')
        self.cell(0, 10, f'Дата: {datetime.now().strftime("%d.%m.%Y")}', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Roboto', 'I', 8)
        self.cell(0, 10, f'Страница {self.page_no()}/{{nb}}', 0, 0, 'C')

    def chapter_title(self, title):
        self.set_font('Roboto', 'B', 12)
        self.cell(0, 10, title, 0, 1, 'L')
        self.ln(4)

    def add_tasks_section(self, tasks):
        self.chapter_title('1. Поставленные задачи:')
        if not tasks:
            self.set_font('Roboto', '', 11)
            self.multi_cell(0, 7, 'Задачи не были поставлены.')
            return

        self.set_font('Roboto', 'B', 10)
        line_height = self.font_size * 1.5
        col_widths = {'num': 10, 'action': 95, 'resp': 50, 'deadline': 35}
        self.cell(col_widths['num'], line_height, '№', 'B', 0, 'C')
        self.cell(col_widths['action'], line_height, 'Задача', 'B', 0, 'C')
        self.cell(col_widths['resp'], line_height, 'Ответственный', 'B', 0, 'C')
        self.cell(col_widths['deadline'], line_height, 'Срок', 'B', 1, 'C')
        self.ln(2)

        self.set_font('Roboto', '', 9)
        line_height_text = self.font_size * 1.5

        for i, task in enumerate(tasks, 1):
            structured_data = task.get('structured') or {}
            # ---> ДОБАВЛЯЕМ ПРОВЕРКИ НА NONE <---
            action = structured_data.get('action') or 'Задача не указана'
            responsible = structured_data.get('responsible_person') or '-'
            deadline_human = structured_data.get('deadline_human') or '-'
            
            deadline_iso = structured_data.get('deadline_iso')
            deadline_display = '-'
            if deadline_iso and deadline_iso != 'null':
                try:
                    formatted_date = datetime.strptime(deadline_iso, '%Y-%m-%d').strftime('%d.%m.%Y')
                    deadline_display = f"{deadline_human}\n(до {formatted_date})" if deadline_human != '-' else f"до {formatted_date}"
                except (ValueError, TypeError):
                    deadline_display = deadline_human
            elif deadline_human != '-':
                deadline_display = deadline_human

            y_start_row = self.get_y()
            x_start_row = self.get_x()
            self.multi_cell(col_widths['num'], line_height_text, str(i), 0, 'C')
            y_after_num = self.get_y()
            self.set_xy(x_start_row + col_widths['num'], y_start_row)
            self.multi_cell(col_widths['action'], line_height_text, action, 0, 'L')
            y_after_action = self.get_y()
            self.set_xy(x_start_row + col_widths['num'] + col_widths['action'], y_start_row)
            self.multi_cell(col_widths['resp'], line_height_text, responsible, 0, 'L')
            y_after_resp = self.get_y()
            self.set_xy(x_start_row + col_widths['num'] + col_widths['action'] + col_widths['resp'], y_start_row)
            self.multi_cell(col_widths['deadline'], line_height_text, deadline_display, 0, 'C')
            y_after_deadline = self.get_y()
            max_y = max(y_after_num, y_after_action, y_after_resp, y_after_deadline)
            self.line(x_start_row, max_y + 1, x_start_row + 190, max_y + 1)
            self.set_y(max_y + 3)

    def add_signatures_section(self, participants):
        self.chapter_title('2. Подписи участников:')
        self.ln(10)
        self.set_font('Roboto', '', 11)
        for p in participants:
            self.cell(100, 10, p.get('role', '-'), 0, 0, 'L')
            self.cell(40, 10, '___________________', 0, 0, 'L')
            self.cell(0, 10, f"({p.get('fio', '')})", 0, 1, 'L')
            self.ln(5)


# --- ЭТА ФУНКЦИЯ ДОЛЖНА БЫТЬ ВНЕ КЛАССА ---
def create_protocol(tasks_list: list, participants_list: list) -> str:
    """
    Главная функция сервиса. Создает PDF и возвращает путь к файлу.
    """
    if not os.path.exists(font_regular_path) or not os.path.exists(font_bold_path):
        raise FileNotFoundError(f"Файлы шрифтов не найдены. Проверьте пути: {font_regular_path}, {font_bold_path}")

    pdf = PDFProtocol()
    pdf.alias_nb_pages()
    pdf.add_font('Roboto', '', font_regular_path, uni=True)
    pdf.add_font('Roboto', 'B', font_bold_path, uni=True)
    pdf.add_font('Roboto', 'I', font_regular_path, uni=True)
    pdf.set_font('Roboto', '', 12)

    pdf.add_page()
    
    # ---> ИСПРАВЛЕНИЕ: ПЕРЕДАЕМ ПОЛНЫЙ СПИСОК ЗАДАЧ НАПРЯМУЮ <---
    pdf.add_tasks_section(tasks_list) 
    
    pdf.add_signatures_section(participants_list)

    os.makedirs(output_dir, exist_ok=True)
    filename = f"protocol_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.pdf"
    filepath = os.path.join(output_dir, filename)
    pdf.output(filepath)
    return filepath