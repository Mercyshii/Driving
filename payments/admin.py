from django.contrib import admin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("id", "student", "amount", "currency", "status", "method", "branch", "created_at")
    list_filter = ("status", "method", "branch")
