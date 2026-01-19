# users/views.py
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.views.generic import DetailView, UpdateView, DeleteView, ListView, CreateView
from django import forms
from django.urls import reverse_lazy, reverse
from django.shortcuts import get_object_or_404
from .models import User
from .forms import UserForm, ProfileForm
from .mixins import RoleRequiredMixin
from schools.models import Branch, DrivingSchool

class UserListView(RoleRequiredMixin, ListView):
    model = User
    template_name = "users/user_list.html"
    context_object_name = "users"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )
    paginate_by = 20

    def get_queryset(self):
        queryset = User.objects.select_related('school', 'branch', 'school__manager', 'branch__manager').exclude(
            role__in=[User.Role.SUPER_ADMIN, User.Role.SCHOOL_ADMIN]
        )
        
        # Apply role-based filtering
        user = self.request.user
        if user.is_school_admin() and user.school:
            queryset = queryset.filter(school=user.school)
        elif user.is_branch_manager() and user.branch:
            queryset = queryset.filter(branch=user.branch)
        
        # Apply search
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                Q(first_name__icontains=search_query) |
                Q(last_name__icontains=search_query) |
                Q(email__icontains=search_query) |
                Q(phone_number__icontains=search_query) |
                Q(username__icontains=search_query) |
                Q(branch__name__icontains=search_query) |
                Q(school__name__icontains=search_query)
            )
        
        # Apply role filter
        role_filter = self.request.GET.get('role')
        if role_filter:
            queryset = queryset.filter(role=role_filter)
        
        # Apply status filter
        return queryset.order_by('first_name', 'last_name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        context['role_filter'] = self.request.GET.get('role', '')
        return context


class StudentListView(RoleRequiredMixin, ListView):
    model = User
    template_name = "users/student_list.html"
    context_object_name = "students"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )
    paginate_by = 20

    def get_queryset(self):
        queryset = User.objects.select_related('school', 'branch').filter(role=User.Role.STUDENT)
        
        # Apply role-based filtering
        user = self.request.user
        if user.is_school_admin() and user.school:
            queryset = queryset.filter(school=user.school)
        elif user.is_branch_manager() and user.branch:
            queryset = queryset.filter(branch=user.branch)
        
        # Apply search
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                Q(first_name__icontains=search_query) |
                Q(last_name__icontains=search_query) |
                Q(email__icontains=search_query) |
                Q(phone_number__icontains=search_query) |
                Q(username__icontains=search_query) |
                Q(branch__name__icontains=search_query)
            )
        
        return queryset.order_by('first_name', 'last_name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        return context


class InstructorListView(RoleRequiredMixin, ListView):
    model = User
    template_name = "users/instructor_list.html"
    context_object_name = "instructors"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )
    paginate_by = 20

    def get_queryset(self):
        queryset = User.objects.select_related('school', 'branch').filter(role=User.Role.INSTRUCTOR)
        
        # Apply role-based filtering
        user = self.request.user
        if user.is_school_admin() and user.school:
            queryset = queryset.filter(school=user.school)
        elif user.is_branch_manager() and user.branch:
            queryset = queryset.filter(branch=user.branch)
        
        # Apply search
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                Q(first_name__icontains=search_query) |
                Q(last_name__icontains=search_query) |
                Q(email__icontains=search_query) |
                Q(phone_number__icontains=search_query) |
                Q(username__icontains=search_query) |
                Q(branch__name__icontains=search_query)
            )
        
        return queryset.order_by('first_name', 'last_name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        return context


class BranchManagerListView(RoleRequiredMixin, ListView):
    model = User
    template_name = "users/branch_manager_list.html"
    context_object_name = "branch_managers"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
    )
    paginate_by = 20

    def get_queryset(self):
        queryset = User.objects.select_related('school', 'branch').filter(role=User.Role.BRANCH_MANAGER)
        
        # Apply role-based filtering
        user = self.request.user
        if user.is_school_admin() and user.school:
            queryset = queryset.filter(school=user.school)
        
        # Apply search
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                Q(first_name__icontains=search_query) |
                Q(last_name__icontains=search_query) |
                Q(email__icontains=search_query) |
                Q(phone_number__icontains=search_query) |
                Q(username__icontains=search_query) |
                Q(branch__name__icontains=search_query)
            )
        
        return queryset.order_by('first_name', 'last_name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        return context


class UserCreateView(RoleRequiredMixin, CreateView):
    model = User
    form_class = UserForm
    template_name = "users/user_form.html"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )

    def get_initial(self):
        initial = super().get_initial()
        role = self.request.GET.get('role')
        if role in ['student', 'instructor', 'branch_manager']:
            initial['role'] = role
        return initial

    def get_success_url(self):
        user = self.object
        if user.role == User.Role.STUDENT:
            return reverse('users:student_list')
        elif user.role == User.Role.INSTRUCTOR:
            return reverse('users:instructor_list')
        elif user.role == User.Role.BRANCH_MANAGER:
            return reverse('users:branch_manager_list')
        else:
            return reverse('users:user_list')

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        creator = self.request.user
        if creator.is_branch_manager():
            if "branch" in form.fields and creator.branch_id:
                form.fields["branch"].queryset = Branch.objects.filter(pk=creator.branch_id)
            if "school" in form.fields and creator.branch and creator.branch.school_id:
                form.fields["school"].queryset = DrivingSchool.objects.filter(pk=creator.branch.school_id)
        elif creator.is_school_admin() and creator.school_id:
            if "school" in form.fields:
                form.fields["school"].queryset = DrivingSchool.objects.filter(pk=creator.school_id)
            if "branch" in form.fields:
                form.fields["branch"].queryset = Branch.objects.filter(school=creator.school)
        return form

    def form_valid(self, form):
        creator = self.request.user
        user = form.save(commit=False)
        if creator.is_school_admin():
            user.school = creator.school
        if creator.is_branch_manager():
            if creator.branch:
                user.branch = creator.branch
                if creator.branch.school:
                    user.school = creator.branch.school
        return super().form_valid(form)

class UserDetailView(LoginRequiredMixin, DetailView):
    model = User
    template_name = "users/user_detail.html"
    context_object_name = "user"
    
    def get_queryset(self):
        # Add permission logic here if needed
        return User.objects.all()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.get_object()
        
        # Determine back URL based on user role
        if user.role == User.Role.STUDENT:
            context['back_url'] = reverse('users:student_list')
            context['back_label'] = 'Back to Students'
        elif user.role == User.Role.INSTRUCTOR:
            context['back_url'] = reverse('users:instructor_list')
            context['back_label'] = 'Back to Instructors'
        elif user.role == User.Role.BRANCH_MANAGER:
            context['back_url'] = reverse('users:branch_manager_list')
            context['back_label'] = 'Back to Branch Managers'
        else:
            context['back_url'] = reverse('users:user_list')
            context['back_label'] = 'Back to Users'
        
        return context

class UserUpdateView(RoleRequiredMixin, UpdateView):
    model = User
    form_class = UserForm
    template_name = "users/user_update_form.html"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        # Make sure we're passing the instance to the form
        kwargs['instance'] = self.get_object()
        return kwargs

    def get_success_url(self):
        user = self.object
        if user.role == User.Role.STUDENT:
            return reverse('users:student_list')
        elif user.role == User.Role.INSTRUCTOR:
            return reverse('users:instructor_list')
        elif user.role == User.Role.BRANCH_MANAGER:
            return reverse('users:branch_manager_list')
        else:
            return reverse('users:user_detail', kwargs={'pk': self.object.pk})
    
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        user = self.request.user
        
        # Limit school and branch choices based on user's role
        if user.is_branch_manager() and user.branch:
            if 'branch' in form.fields:
                form.fields['branch'].queryset = Branch.objects.filter(pk=user.branch_id)
            if 'school' in form.fields and user.branch.school:
                form.fields['school'].queryset = DrivingSchool.objects.filter(pk=user.branch.school_id)
        elif user.is_school_admin() and user.school:
            if 'school' in form.fields:
                form.fields['school'].queryset = DrivingSchool.objects.filter(pk=user.school_id)
            if 'branch' in form.fields:
                form.fields['branch'].queryset = Branch.objects.filter(school=user.school)
                
        # Make username read-only when editing
        if 'username' in form.fields:
            form.fields['username'].widget.attrs['readonly'] = True
            form.fields['username'].help_text = "Username cannot be changed"
            
        # Handle password fields
        if 'password1' in form.fields:
            form.fields['password1'].required = False
            form.fields['password1'].help_text = "Leave blank to keep current password"
            form.fields['password1'].widget.attrs['placeholder'] = "Leave blank to keep current password"
        if 'password2' in form.fields:
            form.fields['password2'].required = False
            form.fields['password2'].help_text = "Enter the same password as before, for verification."
            form.fields['password2'].widget.attrs['placeholder'] = "Leave blank to keep current password"
            
        return form
    
    def form_valid(self, form):
        # Only update password if provided
        if not form.cleaned_data.get('password1'):
            if 'password1' in form.cleaned_data:
                del form.cleaned_data['password1']
        if not form.cleaned_data.get('password2'):
            if 'password2' in form.cleaned_data:
                del form.cleaned_data['password2']
        return super().form_valid(form)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user_obj'] = self.object
        return context

class UserDeleteView(LoginRequiredMixin, DeleteView):
    model = User
    template_name = "users/user_confirm_delete.html"
    
    def get_success_url(self):
        user = self.object
        if user.role == User.Role.STUDENT:
            return reverse('users:student_list')
        elif user.role == User.Role.INSTRUCTOR:
            return reverse('users:instructor_list')
        elif user.role == User.Role.BRANCH_MANAGER:
            return reverse('users:branch_manager_list')
        else:
            return reverse('users:user_list')

class ProfileUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = User
    form_class = ProfileForm
    template_name = "users/profile_edit.html"
    
    def get_object(self, queryset=None):
        return self.request.user
    
    def test_func(self):
        # Only allow users to edit their own profile
        return self.get_object() == self.request.user
    
    def get_success_url(self):
        return reverse('dashboard')  # Redirect to dashboard after successful update