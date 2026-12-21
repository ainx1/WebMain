import time
from rest_framework.permissions import BasePermission, SAFE_METHODS
from PCShop.models import Profile


class TotpRequired(BasePermission):
    message = "Вы не прошли двойную аутентификацию"

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True

        user = request.user
        if not user or not user.is_authenticated:
            self.message = "Необходимо авторизоваться"
            return False

        is_staff_role = user.is_superuser or (
            hasattr(user, 'profile') and user.profile.role == Profile.Role.manager
        )
        if not is_staff_role:
            self.message = "Недостаточно прав для редактирования"
            return False

        totp_activated = request.session.get('totp_activated', False)
        totp_timeout = request.session.get('totp_timeout', 0)

        if not totp_activated or time.time() > totp_timeout:
            self.message = "Пройдите двойную аутентификацию (TOTP) или обновите код"
            return False

        return True

class OrderTotpPermission(TotpRequired):
    def has_permission(self, request, view):
        if request.method == 'POST':
            if request.user and request.user.is_authenticated:
                return True
            self.message = "Необходимо авторизоваться"
            return False

        return super().has_permission(request, view)