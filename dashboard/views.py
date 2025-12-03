from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

from courses.models import Course, Lesson
from exams.models import Exam
from payments.models import Payment
from schools.models import Branch, DrivingSchool
from users.models import User
from vehicles.models import Vehicle


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        if user.is_super_admin():
            context["role"] = "Super Admin"
            context["schools_count"] = DrivingSchool.objects.count()
            context["branches_count"] = Branch.objects.count()
            context["users_count"] = User.objects.count()
            context["courses_count"] = Course.objects.count()
            context["vehicles_count"] = Vehicle.objects.count()
        elif user.is_school_admin() and user.school_id:
            school = user.school
            context["role"] = "School Admin"
            context["school"] = school
            context["branches_count"] = school.branches.count()
            context["students_count"] = User.objects.filter(school=school, role=User.Role.STUDENT).count()
            context["instructors_count"] = User.objects.filter(school=school, role=User.Role.INSTRUCTOR).count()
            context["courses_count"] = Course.objects.filter(school=school).count()
            context["vehicles_count"] = Vehicle.objects.filter(school=school).count()
        elif user.is_branch_manager() and user.branch_id:
            branch = user.branch
            context["role"] = "Branch Manager"
            context["branch"] = branch
            students = User.objects.filter(branch=branch, role=User.Role.STUDENT).select_related('course')
            context["students"] = students
            context["students_count"] = students.count()
            context["instructors_count"] = User.objects.filter(branch=branch, role=User.Role.INSTRUCTOR).count()
            context["lessons_count"] = Lesson.objects.filter(branch=branch).count()
            context["courses_count"] = Course.objects.filter(branch=branch).count()
            context["vehicles_count"] = Vehicle.objects.filter(branch=branch).count()
        elif user.is_instructor():
            context["role"] = "Instructor"
            context["upcoming_lessons"] = Lesson.objects.filter(instructor=user).order_by("scheduled_at")[:10]
        elif user.is_student():
            context["role"] = "Student"
            context["upcoming_lessons"] = Lesson.objects.filter(student=user).order_by("scheduled_at")[:10]
            context["payments"] = Payment.objects.filter(student=user).order_by("-created_at")[:10]
            context["exams"] = Exam.objects.filter(student=user).order_by("-scheduled_at")[:10]
        else:
            context["role"] = "User"
        return context
