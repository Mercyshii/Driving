from django.urls import path
from .views import BranchListView, DrivingSchoolListView, SchoolDetailView

app_name = "schools"

urlpatterns = [
    path("", DrivingSchoolListView.as_view(), name="school_list"),
    path("branches/", BranchListView.as_view(), name="branch_list"),
    path('<int:pk>/', SchoolDetailView.as_view(), name='school_detail'),
]
