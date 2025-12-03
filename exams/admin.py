from django.contrib import admin

from .models import Exam


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ("student", "exam_type", "branch", "scheduled_at", "result_status", "score")
    list_filter = ("exam_type", "result_status", "branch")
