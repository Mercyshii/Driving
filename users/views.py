# users/views.py
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.views.generic import DetailView, UpdateView, DeleteView, ListView, CreateView
from django.urls import reverse_lazy
from .models import User
from .forms import UserForm
from .mixins import RoleRequiredMixin
from schools.models import Branch, DrivingSchool

class UserListView(RoleRequiredMixin, ListView):
    model = User
    template_name = "users/user_list.html"
    context_object_name = "users_by_role"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )

    def get_queryset(self):
        user = self.request.user
        qs = User.objects.select_related('school', 'branch')
        
        # Exclude super admins and school admins
        qs = qs.exclude(role__in=[User.Role.SUPER_ADMIN, User.Role.SCHOOL_ADMIN])
        
        # Apply role-based filtering
        if user.is_school_admin():
            qs = qs.filter(school=user.school)
        elif user.is_branch_manager():
            qs = qs.filter(branch=user.branch)
        elif not user.is_super_admin() and not user.is_school_admin():
            return {}

        # Handle search
        search_query = self.request.GET.get('search', '')
        if search_query:
            qs = qs.filter(
                Q(first_name__icontains=search_query) |
                Q(last_name__icontains=search_query) |
                Q(email__icontains=search_query) |
                Q(phone_number__icontains=search_query)
            )

        # Handle status filter
        status = self.request.GET.get('status')
        if status in ['active', 'inactive']:
            qs = qs.filter(is_active=(status == 'active'))

        # Define role map - only include roles we want to show
        role_map = {
            'instructor': User.Role.INSTRUCTOR,
            'student': User.Role.STUDENT,
        }
        
        # Only show branch managers to super admins and school admins
        if user.is_super_admin() or user.is_school_admin():
            role_map['branch_manager'] = User.Role.BRANCH_MANAGER

        # Handle sorting
        sort = self.request.GET.get('sort', 'first_name')
        order = self.request.GET.get('order', 'asc')
        if sort in ['first_name', 'last_name', 'email', 'date_joined']:
            sort_field = f"{'' if order == 'asc' else '-'}{sort}"
            qs = qs.order_by(sort_field, 'first_name' if sort != 'first_name' else 'last_name')
        else:
            qs = qs.order_by('first_name', 'last_name')

        # If a specific role is requested in the URL, filter by that role
        role_filter = self.request.GET.get('role')
        if role_filter and role_filter in role_map:
            qs = qs.filter(role=role_map[role_filter])
            return {role_filter: qs}

        # Group users by role if no specific role is requested
        users_by_role = {}
        for role_key, role_value in role_map.items():
            role_qs = qs.filter(role=role_value)
            # Only include non-empty role sections
            if role_qs.exists():
                users_by_role[role_key] = role_qs

        return users_by_role
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        context['status_filter'] = self.request.GET.get('status', '')
        context['current_sort'] = self.request.GET.get('sort', 'first_name')
        context['current_order'] = self.request.GET.get('order', 'asc')
        context['role_filter'] = self.request.GET.get('role', '')
        return context

class UserCreateView(RoleRequiredMixin, CreateView):
    model = User
    form_class = UserForm
    template_name = "users/user_form.html"
    success_url = reverse_lazy("users:user_list")
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )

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

class UserUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = UserForm
    template_name = "users/user_form.html"
    success_url = reverse_lazy('users:user_list')

class UserDeleteView(LoginRequiredMixin, DeleteView):
    model = User
    template_name = "users/user_confirm_delete.html"
    success_url = reverse_lazy('users:user_list')