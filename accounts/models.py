from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings


class User(AbstractUser):
    """
    Custom user model extending Django's AbstractUser.
    Adds a 'role' field to distinguish Admins from General Users.
    AUTH_USER_MODEL in settings.py must point to this model.
    """

    class Role(models.TextChoices):
        ADMIN = 'admin', 'Administrator'
        USER = 'user', 'General User'

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.USER,
    )
    email = models.EmailField(unique=True)

    class Meta:
        db_table = 'accounts_user'
        ordering = ['-date_joined']

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    @property
    def is_admin(self):
        """Convenience property for role checks in templates and views."""
        return self.role == self.Role.ADMIN


class AuditLog(models.Model):
    """
    Records every significant action performed in the system.
    Used for accountability, security auditing, and troubleshooting.
    """

    # Action constants — use these when calling log_action()
    ACTION_LOGIN = 'LOGIN'
    ACTION_LOGOUT = 'LOGOUT'
    ACTION_LOGIN_FAILED = 'LOGIN_FAILED'
    ACTION_CREATE_RECORD = 'CREATE_RECORD'
    ACTION_UPDATE_RECORD = 'UPDATE_RECORD'
    ACTION_DELETE_RECORD = 'DELETE_RECORD'
    ACTION_GENERATE_DOC = 'GENERATE_DOC'
    ACTION_CREATE_USER = 'CREATE_USER'
    ACTION_UPDATE_USER = 'UPDATE_USER'
    ACTION_DEACTIVATE_USER = 'DEACTIVATE_USER'

    ACTION_CHOICES = [
        (ACTION_LOGIN, 'Login'),
        (ACTION_LOGOUT, 'Logout'),
        (ACTION_LOGIN_FAILED, 'Login Failed'),
        (ACTION_CREATE_RECORD, 'Create Record'),
        (ACTION_UPDATE_RECORD, 'Update Record'),
        (ACTION_DELETE_RECORD, 'Delete Record'),
        (ACTION_GENERATE_DOC, 'Generate Document'),
        (ACTION_CREATE_USER, 'Create User'),
        (ACTION_UPDATE_USER, 'Update User'),
        (ACTION_DEACTIVATE_USER, 'Deactivate User'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_logs',
    )
    action = models.CharField(max_length=50)
    model_name = models.CharField(max_length=100, blank=True)
    object_id = models.CharField(max_length=50, blank=True)
    details = models.JSONField(default=dict)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'accounts_auditlog'
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['action']),
            models.Index(fields=['timestamp']),
            models.Index(fields=['user']),
        ]

    def __str__(self):
        return f"[{self.timestamp:%Y-%m-%d %H:%M}] {self.user} → {self.action}"
