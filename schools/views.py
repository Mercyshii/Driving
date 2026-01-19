from django.db.models import Q
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.contrib import messages
from django.shortcuts import get_object_or_404

from users.mixins import RoleRequiredMixin
from users.models import User

from .models import Branch, DrivingSchool
from .forms import BranchForm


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
    paginate_by = 20

    def get_queryset(self):
        user = self.request.user
        qs = Branch.objects.select_related("school", "manager").all()
        
        # Apply role-based filtering
        if user.is_super_admin():
            pass  # Can see all branches
        elif user.is_school_admin() and user.school_id:
            qs = qs.filter(school_id=user.school_id)
        elif user.is_branch_manager() and user.branch_id:
            qs = qs.filter(id=user.branch_id)
        else:
            return qs.none()
        
        # Apply search
        search_query = self.request.GET.get('search', '')
        if search_query:
            qs = qs.filter(
                Q(name__icontains=search_query) |
                Q(school__name__icontains=search_query) |
                Q(manager__first_name__icontains=search_query) |
                Q(manager__last_name__icontains=search_query) |
                Q(manager__email__icontains=search_query) |
                Q(address__icontains=search_query) |
                Q(phone__icontains=search_query)
            )
        
        # Apply status filter
        status = self.request.GET.get('status')
        if status == 'active':
            qs = qs.filter(is_active=True)
        elif status == 'inactive':
            qs = qs.filter(is_active=False)
        
        return qs.order_by('school__name', 'name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        context['status_filter'] = self.request.GET.get('status', '')
        return context


class BranchCreateView(RoleRequiredMixin, CreateView):
    model = Branch
    form_class = BranchForm
    template_name = "schools/branch_form.html"
    success_url = reverse_lazy("schools:branch_list")
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
    )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, "Branch created successfully!")
        return super().form_valid(form)


class BranchDetailView(RoleRequiredMixin, DetailView):
    model = Branch
    template_name = "schools/branch_detail.html"
    context_object_name = "branch"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )

    def get_queryset(self):
        user = self.request.user
        qs = Branch.objects.select_related("school", "manager")
        
        if user.is_super_admin():
            return qs
        elif user.is_school_admin() and user.school_id:
            return qs.filter(school_id=user.school_id)
        elif user.is_branch_manager() and user.branch_id:
            return qs.filter(id=user.branch_id)
        else:
            return qs.none()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        branch = self.get_object()
        
        # Get statistics
        context['students_count'] = branch.users.filter(role='student').count()
        context['instructors_count'] = branch.users.filter(role='instructor').count()
        context['vehicles_count'] = branch.vehicles.count()
        
        return context


class BranchUpdateView(RoleRequiredMixin, UpdateView):
    model = Branch
    form_class = BranchForm
    template_name = "schools/branch_form.html"
    success_url = reverse_lazy("schools:branch_list")
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
    )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        messages.success(self.request, "Branch updated successfully!")
        return super().form_valid(form)


class BranchDeleteView(RoleRequiredMixin, DeleteView):
    model = Branch
    template_name = "schools/branch_confirm_delete.html"
    success_url = reverse_lazy("schools:branch_list")
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
    )

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Branch deleted successfully!")
        return super().delete(request, *args, **kwargs)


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
