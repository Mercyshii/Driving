from django.urls import path
from .views import (
    BranchListView, BranchCreateView, BranchDetailView, 
    BranchUpdateView, BranchDeleteView, DrivingSchoolListView, 
    SchoolDetailView
)

app_name = "schools"

urlpatterns = [
    path("", DrivingSchoolListView.as_view(), name="school_list"),
    path("branches/", BranchListView.as_view(), name="branch_list"),
    path("branches/add/", BranchCreateView.as_view(), name="branch_create"),
    path("branches/<int:pk>/", BranchDetailView.as_view(), name="branch_detail"),
    path("branches/<int:pk>/edit/", BranchUpdateView.as_view(), name="branch_update"),
    path("branches/<int:pk>/delete/", BranchDeleteView.as_view(), name="branch_delete"),
    path('<int:pk>/', SchoolDetailView.as_view(), name='school_detail'),
]
