from django.views.generic import ListView

from users.mixins import BranchScopedMixin, RoleRequiredMixin
from users.models import User

from .models import Payment


class PaymentListView(RoleRequiredMixin, BranchScopedMixin, ListView):
    model = Payment
    template_name = "payments/payment_list.html"
    context_object_name = "payments"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
        User.Role.INSTRUCTOR,
        User.Role.STUDENT,
    )

    def get_queryset(self):
        qs = super().get_queryset().select_related("student", "branch")
        user = self.request.user
        if user.is_student():
            return qs.filter(student=user)
        return qs
