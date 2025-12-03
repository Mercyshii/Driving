from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import User


@receiver(post_save, sender=User)
def ensure_school_from_branch(sender, instance: User, **kwargs):
    if instance.branch and not instance.school and instance.branch.school:
        User.objects.filter(pk=instance.pk).update(school=instance.branch.school)
