# users/urls.py
from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

app_name = "users"

urlpatterns = [
    # Authentication URLs
    path("login/", auth_views.LoginView.as_view(template_name="users/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    
    # User management URLs
    path("", views.UserListView.as_view(), name="user_list"),
    path("create/", views.UserCreateView.as_view(), name="user_create"),
    path("<int:pk>/", views.UserDetailView.as_view(), name="user_detail"),
    path("<int:pk>/edit/", views.UserUpdateView.as_view(), name="user_update"),
    path("<int:pk>/delete/", views.UserDeleteView.as_view(), name="user_delete"),
    
    # Role-specific user lists
    path("students/", views.StudentListView.as_view(), name="student_list"),
    path("instructors/", views.InstructorListView.as_view(), name="instructor_list"),
    path("branch-managers/", views.BranchManagerListView.as_view(), name="branch_manager_list"),
    
    # Profile URLs
    path("profile/edit/", views.ProfileUpdateView.as_view(), name="profile_edit"),
]