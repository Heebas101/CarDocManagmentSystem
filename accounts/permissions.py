from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """
    Allows access only to users with role='admin'.
    Use on DRF API views that should be admin-only.
    """
    message = 'You must be an Administrator to perform this action.'

    def has_permission(self, request, view):
        return (
            request.user
            and request.user.is_authenticated
            and request.user.role == 'admin'
        )


class IsAdminOrReadOnly(BasePermission):
    """
    Admins can perform any action (GET, POST, PUT, DELETE).
    General users can only perform safe read-only actions (GET, HEAD, OPTIONS).
    Use on DRF API views for records and documents.
    """
    message = 'You do not have permission to modify this resource.'

    SAFE_METHODS = ('GET', 'HEAD', 'OPTIONS')

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in self.SAFE_METHODS:
            return True
        return request.user.role == 'admin'
