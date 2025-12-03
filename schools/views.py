from django.views.generic import ListView, DetailView

from users.mixins import RoleRequiredMixin
from users.models import User

from .models import Branch, DrivingSchool


class DrivingSchoolListView(RoleRequiredMixin, ListView):
    model = DrivingSchool
    template_name = "schools/school_list.html"
    context_object_name = "schools"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
    )

    def get_queryset(self):
        user = self.request.user
        qs = DrivingSchool.objects.all()
        if user.is_super_admin():
            return qs
        if user.is_school_admin():
            return qs.filter(id=user.school_id)
        return qs.none()


class BranchListView(RoleRequiredMixin, ListView):
    model = Branch
    template_name = "schools/branch_list.html"
    context_object_name = "branches"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )

    def get_queryset(self):
        user = self.request.user
        qs = Branch.objects.select_related("school").all()
        if user.is_super_admin():
            return qs
        if user.is_school_admin() and user.school_id:
            return qs.filter(school_id=user.school_id)
        if user.is_branch_manager() and user.branch_id:
            return qs.filter(id=user.branch_id)
        return qs.none()


class SchoolDetailView(RoleRequiredMixin, DetailView):
    model = DrivingSchool
    template_name = "schools/school_detail.html"
    context_object_name = "school"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
    )

    def get_queryset(self):
        user = self.request.user
        qs = DrivingSchool.objects.all()
        if user.is_super_admin():
            return qs
        if user.is_school_admin():
            return qs.filter(id=user.school_id)
        return qs.none()
