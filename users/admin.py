from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import User


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    fieldsets = DjangoUserAdmin.fieldsets + (
        (
            "Role and assignment",
            {
                "fields": (
                    "role",
                    "school",
                    "branch",
                )
            },
        ),
    )
    list_display = ("username", "email", "role", "school", "branch", "is_active")
    list_filter = ("role", "school", "branch", "is_active")
