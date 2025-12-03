from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied

from users.mixins import BranchScopedMixin, RoleRequiredMixin
from users.models import User
from .models import Vehicle
from .forms import VehicleForm


class VehicleListView(RoleRequiredMixin, BranchScopedMixin, ListView):
    model = Vehicle
    template_name = "vehicles/vehicle_list.html"
    context_object_name = "vehicles"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
        User.Role.INSTRUCTOR,
    )

    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_superuser:
            if self.request.user.is_school_admin():
                queryset = queryset.filter(school=self.request.user.school)
            elif self.request.user.is_branch_manager() or self.request.user.is_instructor():
                queryset = queryset.filter(branch=self.request.user.branch)
        return queryset


class VehicleCreateView(RoleRequiredMixin, LoginRequiredMixin, CreateView):
    model = Vehicle
    form_class = VehicleForm
    template_name = "vehicles/vehicle_form.html"
    success_url = reverse_lazy('vehicles:vehicle_list')
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        if not self.request.user.is_superuser:
            if self.request.user.is_school_admin():
                form.instance.school = self.request.user.school
            elif self.request.user.is_branch_manager():
                form.instance.branch = self.request.user.branch
        return super().form_valid(form)


class VehicleUpdateView(RoleRequiredMixin, LoginRequiredMixin, UpdateView):
    model = Vehicle
    form_class = VehicleForm
    template_name = "vehicles/vehicle_form.html"
    success_url = reverse_lazy('vehicles:vehicle_list')
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_superuser:
            if self.request.user.is_school_admin():
                queryset = queryset.filter(school=self.request.user.school)
            elif self.request.user.is_branch_manager():
                queryset = queryset.filter(branch=self.request.user.branch)
        return queryset


class VehicleDetailView(RoleRequiredMixin, LoginRequiredMixin, DetailView):
    model = Vehicle
    template_name = "vehicles/vehicle_detail.html"
    context_object_name = "vehicle"
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
        User.Role.INSTRUCTOR,
    )

    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_superuser:
            if self.request.user.is_school_admin():
                queryset = queryset.filter(school=self.request.user.school)
            elif self.request.user.is_branch_manager() or self.request.user.is_instructor():
                queryset = queryset.filter(branch=self.request.user.branch)
        return queryset


class VehicleDeleteView(RoleRequiredMixin, LoginRequiredMixin, DeleteView):
    model = Vehicle
    template_name = "vehicles/vehicle_confirm_delete.html"
    success_url = reverse_lazy('vehicles:vehicle_list')
    allowed_roles = (
        User.Role.SUPER_ADMIN,
        User.Role.SCHOOL_ADMIN,
        User.Role.BRANCH_MANAGER,
    )

    def get_queryset(self):
        queryset = super().get_queryset()
        if not self.request.user.is_superuser:
            if self.request.user.is_school_admin():
                queryset = queryset.filter(school=self.request.user.school)
            elif self.request.user.is_branch_manager():
                queryset = queryset.filter(branch=self.request.user.branch)
        return queryset
