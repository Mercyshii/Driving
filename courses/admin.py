from django.contrib import admin

from .models import Attendance, Course, CourseEnrollment, Lesson


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ("name", "school", "branch", "price", "is_active")
    list_filter = ("school", "branch", "is_active")


@admin.register(CourseEnrollment)
class CourseEnrollmentAdmin(admin.ModelAdmin):
    list_display = ("course", "student", "branch", "status", "start_date", "progress")
    list_filter = ("status", "branch")


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ("course", "student", "instructor", "branch", "scheduled_at", "status")
    list_filter = ("status", "branch", "instructor")


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ("lesson", "student", "status", "marked_at")
    list_filter = ("status",)
