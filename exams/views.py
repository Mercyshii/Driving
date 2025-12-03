from django.views.generic import ListView

from users.mixins import BranchScopedMixin, RoleRequiredMixin
from users.models import User

from .models import Exam


class ExamListView(RoleRequiredMixin, BranchScopedMixin, ListView):
    model = Exam
    template_name = "exams/exam_list.html"
    context_object_name = "exams"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
        User.Role.INSTRUCTOR,
        User.Role.STUDENT,
    )

    def get_queryset(self):
        qs = super().get_queryset().select_related("student", "branch", "course")
        user = self.request.user
        if user.is_student():
            return qs.filter(student=user)
        if user.is_instructor():
            return qs.filter(examiner=user)
        return qs
