from typing import Any, Tuple

from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied

from .models import User


class RoleRequiredMixin(LoginRequiredMixin):
    allowed_roles: Tuple[str, ...] = ()
    
    def dispatch(self, request, *args: Any, **kwargs: Any):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
            
        # If no specific roles are required, allow access to any authenticated user
        if not self.allowed_roles:
            return super().dispatch(request, *args, **kwargs)
            
        # Check if user's role is in the allowed roles
        if request.user.role not in self.allowed_roles:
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
