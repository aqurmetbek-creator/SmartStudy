class TaskValidator:
    @staticmethod
    def validate_task_data(form_data):
        errors = []
        if not form_data.get('title'):
            errors.append("Тапсырма атауы толтырылуы тиіс.")
        if not form_data.get('subject'):
            errors.append("Пән атауы толтырылуы тиіс.")
        if not form_data.get('deadline'):
            errors.append("Мерзімі белгіленуі тиіс.")
        return errors
