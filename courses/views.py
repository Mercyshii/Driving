from django.views.generic import CreateView, ListView, UpdateView, DeleteView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db import transaction
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse

from .models import Course, Lesson
from .forms import CourseForm, CourseDocumentFormSet, LessonForm
from users.models import User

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
        User.Role.STUDENT,
    )

    def get_queryset(self):
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_student():
            # Students can only see courses from their school and branch
            if user.branch:
                queryset = queryset.filter(branch=user.branch)
            else:
                queryset = queryset.filter(school=user.school)
        elif user.is_instructor():
            # Instructors can see courses from their school and branch
            if user.branch:
                queryset = queryset.filter(branch=user.branch)
            else:
                queryset = queryset.filter(school=user.school)
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        courses = context['courses']
        
        # Calculate statistics
        total_duration = sum(course.duration_hours for course in courses)
        
        context['total_duration'] = total_duration
        
        return context


class CourseCreateView(RoleRequiredMixin, BranchScopedMixin, CreateView):
    model = Course
    template_name = "courses/course_form.html"
    form_class = CourseForm
    success_url = reverse_lazy("courses:course_list")
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['document_formset'] = CourseDocumentFormSet(self.request.POST, self.request.FILES)
        else:
            context['document_formset'] = CourseDocumentFormSet()
        return context

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        context = self.get_context_data()
        document_formset = context['document_formset']
        
        with transaction.atomic():
            # Automatically set school based on user
            user = self.request.user
            if user.is_school_admin():
                form.instance.school = user.school
            elif user.is_branch_manager:
                form.instance.school = user.branch.school
                # Ensure branch is set to user's branch (disabled field won't be in POST data)
                form.instance.branch = user.branch
            elif user.is_super_admin:
                # For super admin, use the first school or handle as needed
                from schools.models import DrivingSchool
                form.instance.school = DrivingSchool.objects.first()
            
            form.instance.created_by = self.request.user
            self.object = form.save()
            
            if document_formset.is_valid():
                document_formset.instance = self.object
                document_formset.save()
                for doc_form in document_formset:
                    if doc_form.cleaned_data and not doc_form.cleaned_data.get('DELETE'):
                        doc_form.instance.uploaded_by = self.request.user
                        doc_form.save()
            else:
                messages.error(self.request, 'Please correct the document upload errors.')
                return self.form_invalid(form)
        
        messages.success(self.request, f'Course "{self.object.name}" created successfully!')
        return super().form_valid(form)


class CourseUpdateView(RoleRequiredMixin, BranchScopedMixin, UpdateView):
    model = Course
    template_name = "courses/course_form.html"
    form_class = CourseForm
    success_url = reverse_lazy("courses:course_list")
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['document_formset'] = CourseDocumentFormSet(
                self.request.POST, 
                self.request.FILES, 
                instance=self.object
            )
        else:
            context['document_formset'] = CourseDocumentFormSet(instance=self.object)
        return context

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        context = self.get_context_data()
        document_formset = context['document_formset']
        
        with transaction.atomic():
            # Automatically set school based on user
            user = self.request.user
            if user.is_school_admin():
                form.instance.school = user.school
            elif user.is_branch_manager:
                form.instance.school = user.branch.school
                # Ensure branch is set to user's branch (disabled field won't be in POST data)
                form.instance.branch = user.branch
            elif user.is_super_admin:
                # For super admin, use the first school or handle as needed
                from schools.models import DrivingSchool
                form.instance.school = DrivingSchool.objects.first()
            
            self.object = form.save()
            
            if document_formset.is_valid():
                document_formset.instance = self.object
                document_formset.save()
                for doc_form in document_formset:
                    if doc_form.cleaned_data and not doc_form.cleaned_data.get('DELETE'):
                        if not doc_form.instance.uploaded_by:
                            doc_form.instance.uploaded_by = self.request.user
                        doc_form.save()
            else:
                messages.error(self.request, 'Please correct the document upload errors.')
                return self.form_invalid(form)
        
        messages.success(self.request, f'Course "{self.object.name}" updated successfully!')
        return super().form_valid(form)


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

    def get_queryset(self):
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_student():
            # Students can only see courses from their school and branch
            if user.branch:
                queryset = queryset.filter(branch=user.branch)
            else:
                queryset = queryset.filter(school=user.school)
        elif user.is_instructor():
            # Instructors can see courses from their school and branch
            if user.branch:
                queryset = queryset.filter(branch=user.branch)
            else:
                queryset = queryset.filter(school=user.school)
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['documents'] = self.object.documents.all()
        return context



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


class LessonCreateView(RoleRequiredMixin, BranchScopedMixin, CreateView):
    model = Lesson
    template_name = "courses/lesson_form.html"
    form_class = LessonForm
    success_url = reverse_lazy("courses:lesson_list")
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
        User.Role.INSTRUCTOR,
    )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return context

    def form_valid(self, form):
        user = self.request.user
        if user.is_school_admin():
            if form.instance.branch and form.instance.branch.school != user.school:
                form.add_error('branch', 'You can only create lessons for branches in your school.')
                return self.form_invalid(form)
        elif user.is_branch_manager:
            form.instance.branch = user.branch
        elif user.is_instructor:
            form.instance.instructor = user
        
        # Handle completion timestamp
        if form.instance.status == 'completed':
            from django.utils import timezone
            form.instance.completed_at = timezone.now()
        
        messages.success(self.request, 'Lesson created successfully!')
        return super().form_valid(form)


class LessonDetailView(RoleRequiredMixin, BranchScopedMixin, DetailView):
    model = Lesson
    template_name = "courses/lesson_detail.html"
    context_object_name = "lesson"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
        User.Role.INSTRUCTOR,
        User.Role.STUDENT,
    )

    def get_queryset(self):
        user = self.request.user
        queryset = super().get_queryset()
        
        if user.is_student():
            return queryset.filter(student=user)
        elif user.is_instructor():
            return queryset.filter(instructor=user)
        
        return queryset


class LessonUpdateView(RoleRequiredMixin, BranchScopedMixin, UpdateView):
    model = Lesson
    template_name = "courses/lesson_form.html"
    form_class = LessonForm
    success_url = reverse_lazy("courses:lesson_list")
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
        User.Role.INSTRUCTOR,
    )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        user = self.request.user
        if user.is_school_admin():
            if form.instance.branch and form.instance.branch.school != user.school:
                form.add_error('branch', 'You can only create lessons for branches in your school.')
                return self.form_invalid(form)
        elif user.is_branch_manager:
            form.instance.branch = user.branch
        elif user.is_instructor:
            form.instance.instructor = user
        
        # Handle completion timestamp
        if form.instance.status == 'completed':
            from django.utils import timezone
            form.instance.completed_at = timezone.now()
        elif form.instance.status != 'completed' and form.instance.completed_at:
            # Clear completion timestamp if status is no longer completed
            form.instance.completed_at = None
        
        messages.success(self.request, 'Lesson updated successfully!')
        return super().form_valid(form)


class LessonDeleteView(RoleRequiredMixin, BranchScopedMixin, DeleteView):
    model = Lesson
    template_name = "courses/lesson_confirm_delete.html"
    success_url = reverse_lazy("courses:lesson_list")
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
        User.Role.INSTRUCTOR,
    )

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, 'Lesson deleted successfully!')
        return super().delete(request, *args, **kwargs)
