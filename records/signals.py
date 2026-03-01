from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.db import transaction


@receiver(pre_save, sender='records.VehicleRecord')
def generate_reference_number(sender, instance, **kwargs):
    """
    Auto-generate a sequential reference number (UA1, UA2, ...) before
    the first save. Uses select_for_update() inside an atomic transaction
    to prevent duplicate numbers under concurrent requests.
    """
    if not instance.reference_number:
        with transaction.atomic():
            last_record = (
                sender.objects
                .select_for_update()
                .order_by('-id')
                .first()
            )
            if last_record and last_record.reference_number:
                # Extract the numeric part: "UA15" → 15
                last_num = int(last_record.reference_number.replace('UA', ''))
                new_num = last_num + 1
            else:
                new_num = 1

            instance.reference_number = f'UA{new_num}'
