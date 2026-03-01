from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from .decorators import AdminRequiredMixin, LoginRequiredMixin
from .forms import (
    ChangePasswordForm,
    LoginForm,
    ProfileUpdateForm,
    UserCreationForm,
    UserUpdateForm,
)
from .models import AuditLog, User
from .utils import log_action


# ──────────────────────────────────────────────
# Error handlers (referenced in config/urls.py)
# ──────────────────────────────────────────────

def error_403(request, exception=None):
    return render(request, 'errors/403.html', status=403)


def error_404(request, exception=None):
    return render(request, 'errors/404.html', status=404)


def error_500(request):
    return render(request, 'errors/500.html', status=500)


# ──────────────────────────────────────────────
# Authentication
# ──────────────────────────────────────────────

class CustomLoginView(View):
    """Login page. Redirects to LOGIN_REDIRECT_URL on success."""
    template_name = 'accounts/login.html'

    def get(self, request):
        if request.user.is_authenticated:
            return redirect('records:list')
        form = LoginForm(request)
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            log_action(
                user=user,
                action=AuditLog.ACTION_LOGIN,
                request=request,
            )
            next_url = request.GET.get('next', 'records:record_list')
            return redirect(next_url)
        else:
            # Log failed attempt if we can identify the username
            username = request.POST.get('username', '')
            user_obj = User.objects.filter(username=username).first()
            log_action(
                user=user_obj,
                action=AuditLog.ACTION_LOGIN_FAILED,
                details={'username': username},
                request=request,
            )
            messages.error(request, 'Invalid username or password.')
        return render(request, self.template_name, {'form': form})


class CustomLogoutView(View):
    """POST-only logout to prevent CSRF issues with GET logout."""

    def post(self, request):
        if request.user.is_authenticated:
            log_action(
                user=request.user,
                action=AuditLog.ACTION_LOGOUT,
                request=request,
            )
        logout(request)
        messages.success(request, 'You have been logged out.')
        return redirect('accounts:login')

    # Allow GET logout during development for convenience
    def get(self, request):
        return self.post(request)


# ──────────────────────────────────────────────
# User management (Admin only)
# ──────────────────────────────────────────────

class UserListView(AdminRequiredMixin, View):
    """Paginated list of all user accounts."""
    template_name = 'accounts/user_list.html'
    paginate_by = 20

    def get(self, request):
        qs = User.objects.all().order_by('username')
        search = request.GET.get('q', '').strip()
        if search:
            qs = qs.filter(username__icontains=search) | \
                 qs.filter(email__icontains=search) | \
                 qs.filter(first_name__icontains=search) | \
                 qs.filter(last_name__icontains=search)
        paginator = Paginator(qs, self.paginate_by)
        page = paginator.get_page(request.GET.get('page'))
        return render(request, self.template_name, {
            'page_obj': page,
            'search': search,
        })


class UserCreateView(AdminRequiredMixin, View):
    """Admin creates a new user account."""
    template_name = 'accounts/user_form.html'

    def get(self, request):
        form = UserCreationForm()
        return render(request, self.template_name, {'form': form, 'action': 'Create'})

    def post(self, request):
        form = UserCreationForm(request.POST)
        if form.is_valid():
            new_user = form.save()
            log_action(
                user=request.user,
                action=AuditLog.ACTION_CREATE_USER,
                model_name='User',
                object_id=new_user.pk,
                details={'username': new_user.username, 'role': new_user.role},
                request=request,
            )
            messages.success(request, f'User "{new_user.username}" created successfully.')
            return redirect('accounts:user_list')
        return render(request, self.template_name, {'form': form, 'action': 'Create'})


class UserUpdateView(AdminRequiredMixin, View):
    """Admin edits an existing user account."""
    template_name = 'accounts/user_form.html'

    def get(self, request, pk):
        user_obj = get_object_or_404(User, pk=pk)
        form = UserUpdateForm(instance=user_obj)
        return render(request, self.template_name, {
            'form': form,
            'action': 'Edit',
            'target_user': user_obj,
        })

    def post(self, request, pk):
        user_obj = get_object_or_404(User, pk=pk)
        form = UserUpdateForm(request.POST, instance=user_obj)
        if form.is_valid():
            form.save()
            log_action(
                user=request.user,
                action=AuditLog.ACTION_UPDATE_USER,
                model_name='User',
                object_id=user_obj.pk,
                details={'username': user_obj.username},
                request=request,
            )
            messages.success(request, f'User "{user_obj.username}" updated successfully.')
            return redirect('accounts:user_list')
        return render(request, self.template_name, {
            'form': form,
            'action': 'Edit',
            'target_user': user_obj,
        })


class UserDeactivateView(AdminRequiredMixin, View):
    """
    Admin deactivates a user (sets is_active=False).
    Cannot deactivate your own account.
    """

    def post(self, request, pk):
        user_obj = get_object_or_404(User, pk=pk)
        if user_obj == request.user:
            messages.error(request, 'You cannot deactivate your own account.')
            return redirect('accounts:user_list')
        user_obj.is_active = False
        user_obj.save(update_fields=['is_active'])
        log_action(
            user=request.user,
            action=AuditLog.ACTION_DEACTIVATE_USER,
            model_name='User',
            object_id=user_obj.pk,
            details={'username': user_obj.username},
            request=request,
        )
        messages.success(request, f'User "{user_obj.username}" has been deactivated.')
        return redirect('accounts:user_list')


# ──────────────────────────────────────────────
# Profile (any authenticated user)
# ──────────────────────────────────────────────

class ProfileView(LoginRequiredMixin, View):
    """View and update your own profile."""
    template_name = 'accounts/profile.html'

    def get(self, request):
        form = ProfileUpdateForm(instance=request.user)
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = ProfileUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('accounts:profile')
        return render(request, self.template_name, {'form': form})


class ChangePasswordView(LoginRequiredMixin, View):
    """Change your own password."""
    template_name = 'accounts/change_password.html'

    def get(self, request):
        form = ChangePasswordForm(request.user)
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = ChangePasswordForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            # Keep the user logged in after password change
            update_session_auth_hash(request, user)
            messages.success(request, 'Password changed successfully.')
            return redirect('accounts:profile')
        return render(request, self.template_name, {'form': form})


# ──────────────────────────────────────────────
# Audit Log (Admin only)
# ──────────────────────────────────────────────

class AuditLogView(AdminRequiredMixin, View):
    """Paginated, filterable audit log viewer."""
    template_name = 'accounts/audit_log.html'
    paginate_by = 50

    def get(self, request):
        qs = AuditLog.objects.select_related('user').order_by('-timestamp')

        # Optional filters
        action_filter = request.GET.get('action', '').strip()
        user_filter = request.GET.get('user', '').strip()

        if action_filter:
            qs = qs.filter(action=action_filter)
        if user_filter:
            qs = qs.filter(user__username__icontains=user_filter)

        paginator = Paginator(qs, self.paginate_by)
        page = paginator.get_page(request.GET.get('page'))

        # Build action choices for filter dropdown
        action_choices = AuditLog.ACTION_CHOICES if hasattr(AuditLog, 'ACTION_CHOICES') else []

        return render(request, self.template_name, {
            'page_obj': page,
            'action_filter': action_filter,
            'user_filter': user_filter,
            'action_choices': action_choices,
        })
