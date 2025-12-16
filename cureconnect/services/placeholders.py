class MockService:
    @staticmethod
    def get_dashboard_stats():
        return {
            'total_patients': 0,
            'appointments_today': 0,
            'tokens_running': 0,
            'pending_tokens': 0
        }

    @staticmethod
    def get_patients():
        return []

    @staticmethod
    def get_appointments():
        return []

    @staticmethod
    def get_doctors():
        return []

    @staticmethod
    def get_user_appointments(email):
        return []