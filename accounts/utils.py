from django.db import models
from django.conf import settings
from accounts.models import AuditLog


def log_action(user, action, model_name='', object_id='', details=None, request=None):
    """
    Create an AuditLog entry for a significant system action.

    Usage:
        from accounts.utils import log_action
        log_action(request.user, AuditLog.ACTION_CREATE_RECORD,
                   model_name='VehicleRecord', object_id=record.reference_number,
                   details={'ref': record.reference_number}, request=request)

    Args:
        user:       The User instance performing the action (or None for system actions)
        action:     One of the AuditLog.ACTION_* constants
        model_name: The model class name (e.g. 'VehicleRecord')
        object_id:  String identifier for the object (e.g. reference number or pk)
        details:    Dict with any extra context to store as JSON
        request:    The current HttpRequest (used to extract the client IP)
    """
    ip = None
    if request:
        forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if forwarded_for:
            # Take the first IP in the chain (client's real IP)
            ip = forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR')

    AuditLog.objects.create(
        user=user,
        action=action,
        model_name=model_name,
        object_id=str(object_id),
        details=details or {},
        ip_address=ip,
    )
