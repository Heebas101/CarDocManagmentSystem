from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from django.shortcuts import redirect


def admin_required(view_func=None, *, raise_exception=False):
    """
    Decorator for views that require the user to have role='admin'.

    Usage:
        @admin_required
        def my_view(request): ...

        @admin_required(raise_exception=True)
        def my_view(request): ...

    If raise_exception=True, raises PermissionDenied (renders 403).
    Otherwise redirects to the records list with an error message.
    """
    def decorator(func):
        @wraps(func)
        @login_required
        def _wrapped_view(request, *args, **kwargs):
            if request.user.role != 'admin':
                if raise_exception:
                    raise PermissionDenied
                messages.error(
                    request,
                    'You do not have permission to access this page.'
                )
                return redirect('records:record_list')
            return func(request, *args, **kwargs)
        return _wrapped_view

    if view_func is not None:
        # Called as @admin_required (no parentheses)
        return decorator(view_func)
    # Called as @admin_required(...) with keyword args
    return decorator


class AdminRequiredMixin:
    """
    Class-based view mixin requiring role='admin'.
    Must be the leftmost base class.

    Usage:
        class MyView(AdminRequiredMixin, ListView): ...
    """

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            from django.conf import settings
            return redirect(f"{settings.LOGIN_URL}?next={request.path}")
        if request.user.role != 'admin':
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)


class LoginRequiredMixin:
    """
    Class-based view mixin requiring authentication only (any role).
    Must be the leftmost base class.

    Usage:
        class MyView(LoginRequiredMixin, DetailView): ...
    """

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            from django.conf import settings
            return redirect(f"{settings.LOGIN_URL}?next={request.path}")
        return super().dispatch(request, *args, **kwargs)
