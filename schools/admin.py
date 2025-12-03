from django.contrib import admin

from .models import Branch, DrivingSchool


@admin.register(DrivingSchool)
class DrivingSchoolAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "is_active", "created_at")
    list_filter = ("is_active",)


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ("name", "school", "manager", "is_active")
    list_filter = ("school", "is_active")
