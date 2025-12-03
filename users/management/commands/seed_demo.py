from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from courses.models import Attendance, Course, CourseEnrollment, Lesson
from exams.models import Exam
from payments.models import Payment
from schools.models import Branch, DrivingSchool
from users.models import User
from vehicles.models import Vehicle


class Command(BaseCommand):
    help = "Seed demo data: 1 super admin, 1 school admin with 2 branches, managers, instructors, students, vehicles, courses, lessons, payments, exams."

    def handle(self, *args, **options):
        if User.objects.filter(username="superadmin").exists():
            self.stdout.write(self.style.WARNING("Demo data already exists. Skipping."))
            return

        # Super admin
        super_admin = User.objects.create_superuser(
            username="superadmin",
            email="superadmin@example.com",
            password="admin123",
            role=User.Role.SUPER_ADMIN,
        )

        # School admin
        school_admin = User.objects.create_user(
            username="schooladmin",
            email="schooladmin@example.com",
            password="admin123",
            role=User.Role.SCHOOL_ADMIN,
        )
        school_admin.is_staff = True
        school_admin.save()

        # School
        school = DrivingSchool.objects.create(
            name="Alpha Driving School",
            owner=school_admin,
            address="Main Street, City",
            phone="+1234567890",
            email="info@alphadriving.example.com",
            allow_student_self_booking=True,
        )

        school_admin.school = school
        school_admin.save(update_fields=["school"])

        # Branches
        branch1 = Branch.objects.create(
            school=school,
            name="Downtown Branch",
            code="DT",
            address="Downtown Road 1",
            phone="+1111111111",
            allow_student_self_booking=True,
        )
        branch2 = Branch.objects.create(
            school=school,
            name="Uptown Branch",
            code="UT",
            address="Uptown Avenue 5",
            phone="+2222222222",
            allow_student_self_booking=False,
        )

        # Branch managers
        manager1 = User.objects.create_user(
            username="branchmanager1",
            email="bm1@example.com",
            password="admin123",
            role=User.Role.BRANCH_MANAGER,
            school=school,
            branch=branch1,
        )
        manager2 = User.objects.create_user(
            username="branchmanager2",
            email="bm2@example.com",
            password="admin123",
            role=User.Role.BRANCH_MANAGER,
            school=school,
            branch=branch2,
        )
        branch1.manager = manager1
        branch1.save(update_fields=["manager"])
        branch2.manager = manager2
        branch2.save(update_fields=["manager"])

        # Instructors
        instructor1 = User.objects.create_user(
            username="instructor1",
            email="instructor1@example.com",
            password="admin123",
            role=User.Role.INSTRUCTOR,
            school=school,
            branch=branch1,
        )
        instructor2 = User.objects.create_user(
            username="instructor2",
            email="instructor2@example.com",
            password="admin123",
            role=User.Role.INSTRUCTOR,
            school=school,
            branch=branch2,
        )

        # Students
        student1 = User.objects.create_user(
            username="student1",
            email="student1@example.com",
            password="admin123",
            role=User.Role.STUDENT,
            school=school,
            branch=branch1,
        )
        student2 = User.objects.create_user(
            username="student2",
            email="student2@example.com",
            password="admin123",
            role=User.Role.STUDENT,
            school=school,
            branch=branch2,
        )

        # Vehicles
        vehicle1 = Vehicle.objects.create(
            school=school,
            branch=branch1,
            plate_number="KAA 123A",
            make="Toyota",
            model="Vitz",
            year=2015,
            transmission="Automatic",
            fuel_type="Petrol",
            instructor=instructor1,
        )
        vehicle2 = Vehicle.objects.create(
            school=school,
            branch=branch2,
            plate_number="KBB 456B",
            make="Nissan",
            model="Note",
            year=2016,
            transmission="Manual",
            fuel_type="Petrol",
            instructor=instructor2,
        )

        # Courses
        course1 = Course.objects.create(
            school=school,
            branch=branch1,
            name="Beginner Driving Course",
            description="Basic driving skills and road safety.",
            duration_hours=20,
            price=200.00,
        )
        course2 = Course.objects.create(
            school=school,
            branch=branch2,
            name="Advanced Driving Course",
            description="Advanced maneuvers and highway driving.",
            duration_hours=15,
            price=250.00,
        )

        today = date.today()

        enrollment1 = CourseEnrollment.objects.create(
            course=course1,
            student=student1,
            branch=branch1,
            start_date=today,
        )
        enrollment2 = CourseEnrollment.objects.create(
            course=course2,
            student=student2,
            branch=branch2,
            start_date=today,
        )

        now = timezone.now()

        lesson1 = Lesson.objects.create(
            course=course1,
            student=student1,
            instructor=instructor1,
            branch=branch1,
            vehicle=vehicle1,
            scheduled_at=now + timedelta(days=1),
            duration_minutes=60,
        )
        lesson2 = Lesson.objects.create(
            course=course1,
            student=student1,
            instructor=instructor1,
            branch=branch1,
            vehicle=vehicle1,
            scheduled_at=now + timedelta(days=2),
            duration_minutes=60,
        )
        lesson3 = Lesson.objects.create(
            course=course2,
            student=student2,
            instructor=instructor2,
            branch=branch2,
            vehicle=vehicle2,
            scheduled_at=now + timedelta(days=1),
            duration_minutes=60,
        )

        Attendance.objects.create(
            lesson=lesson1,
            student=student1,
            status=Attendance.Status.PRESENT,
        )

        Payment.objects.create(
            student=student1,
            course_enrollment=enrollment1,
            branch=branch1,
            amount=course1.price,
            currency="USD",
            status=Payment.Status.PAID,
            method=Payment.Method.CASH,
            paid_at=now,
        )
        Payment.objects.create(
            student=student2,
            course_enrollment=enrollment2,
            branch=branch2,
            amount=course2.price,
            currency="USD",
            status=Payment.Status.PAID,
            method=Payment.Method.CARD,
            paid_at=now,
        )

        Exam.objects.create(
            course=course1,
            student=student1,
            branch=branch1,
            examiner=instructor1,
            exam_type=Exam.ExamType.THEORY,
            scheduled_at=now + timedelta(days=7),
            result_status=Exam.Status.SCHEDULED,
        )
        Exam.objects.create(
            course=course1,
            student=student1,
            branch=branch1,
            examiner=instructor1,
            exam_type=Exam.ExamType.ROAD,
            scheduled_at=now + timedelta(days=10),
            result_status=Exam.Status.SCHEDULED,
        )

        self.stdout.write(self.style.SUCCESS("Demo data created successfully."))
