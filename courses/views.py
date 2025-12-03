from django.views.generic import CreateView, ListView, UpdateView, DeleteView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.shortcuts import get_object_or_404
from django.core.exceptions import PermissionDenied
from users.models import User
from .models import Course, Lesson


class RoleRequiredMixin(LoginRequiredMixin):
    allowed_roles = ()

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if self.allowed_roles and request.user.role not in self.allowed_roles:
            raise PermissionDenied("You don't have permission to access this page.")
        return super().dispatch(request, *args, **kwargs)


class BranchScopedMixin:
    def get_branch(self):
        user = self.request.user
        if user.is_super_admin():
            return None
        if user.is_school_admin():
            return None
        return user.branch

    def get_queryset(self):
        qs = super().get_queryset()
        branch = self.get_branch()
        user = self.request.user
        if branch is None and user.is_school_admin() and hasattr(self.model, "school"):
            return qs.filter(school=user.school)
        if branch is None:
            return qs
        if hasattr(self.model, "branch"):
            return qs.filter(branch=branch)
        return qs


class CourseListView(RoleRequiredMixin, BranchScopedMixin, ListView):
    model = Course
    template_name = "courses/course_list.html"
    context_object_name = "courses"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
        User.Role.INSTRUCTOR,
    )


class CourseCreateView(RoleRequiredMixin, BranchScopedMixin, CreateView):
    model = Course
    template_name = "courses/course_form.html"
    fields = ['name', 'description', 'duration_hours', 'price', 'school', 'branch']
    success_url = reverse_lazy("courses:course_list")
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        user = self.request.user
        
        # Filter schools and branches based on user role
        if user.is_school_admin():
            form.fields['school'].queryset = form.fields['school'].queryset.filter(id=user.school_id)
            form.fields['branch'].queryset = form.fields['branch'].queryset.filter(school=user.school)
        elif user.is_branch_manager():
            form.fields['school'].queryset = form.fields['school'].queryset.filter(id=user.branch.school_id)
            form.fields['branch'].queryset = form.fields['branch'].queryset.filter(id=user.branch_id)
        
        return form

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)


class CourseUpdateView(RoleRequiredMixin, BranchScopedMixin, UpdateView):
    model = Course
    template_name = "courses/course_form.html"
    fields = ['name', 'description', 'duration_hours', 'price', 'school', 'branch']
    success_url = reverse_lazy("courses:course_list")
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )
    
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        user = self.request.user
        
        # Filter schools and branches based on user role
        if user.is_school_admin():
            form.fields['school'].queryset = form.fields['school'].queryset.filter(id=user.school_id)
            form.fields['branch'].queryset = form.fields['branch'].queryset.filter(school=user.school)
        elif user.is_branch_manager():
            form.fields['school'].queryset = form.fields['school'].queryset.filter(id=user.branch.school_id)
            form.fields['branch'].queryset = form.fields['branch'].queryset.filter(id=user.branch_id)
        
        return form


class CourseDeleteView(RoleRequiredMixin, BranchScopedMixin, DeleteView):
    model = Course
    template_name = "courses/course_confirm_delete.html"
    success_url = reverse_lazy("courses:course_list")
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )


class CourseDetailView(RoleRequiredMixin, BranchScopedMixin, DetailView):
    model = Course
    template_name = "courses/course_detail.html"
    context_object_name = "course"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
        User.Role.INSTRUCTOR,
        User.Role.STUDENT,
    )



class LessonListView(RoleRequiredMixin, BranchScopedMixin, ListView):
    model = Lesson
    template_name = "courses/lesson_list.html"
    context_object_name = "lessons"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
        User.Role.INSTRUCTOR,
        User.Role.STUDENT,
    )

    def get_queryset(self):
        qs = super().get_queryset().select_related("course", "student", "instructor")
        user = self.request.user
        if user.is_instructor():
            return qs.filter(instructor=user)
        if user.is_student():
            return qs.filter(student=user)
        return qs
