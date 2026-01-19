from django.conf import settings
from django.db import models


class Course(models.Model):
    school = models.ForeignKey(
        "schools.DrivingSchool",
        on_delete=models.CASCADE,
        related_name="courses",
    )
    branch = models.ForeignKey(
        "schools.Branch",
        on_delete=models.CASCADE,
        related_name="courses",
        null=True,
        blank=True,
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    duration_hours = models.PositiveIntegerField(default=10)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name


class CourseDocument(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="documents")
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to="course_documents/")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    def __str__(self) -> str:
        return f"{self.course.name} - {self.title}"

    class Meta:
        ordering = ["-uploaded_at"]


class CourseEnrollment(models.Model):
    class Status(models.TextChoices):
        ENROLLED = "enrolled", "Enrolled"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="enrollments",
    )
    branch = models.ForeignKey(
        "schools.Branch",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="enrollments",
    )
    start_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ENROLLED)
    progress = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    class Meta:
        unique_together = ("course", "student")

    def __str__(self) -> str:
        return f"{self.student} - {self.course}"


class Lesson(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"
        NO_SHOW = "no_show", "No Show"
    
    class ClassType(models.TextChoices):
        A1 = "A1", "A1 (Motorcycle)"
        A2 = "A2", "A2 (Motorcycle)"
        A3 = "A3", "A3 (Motorcycle)"
        B1 = "B1", "B1 (Light Vehicle)"
        B2 = "B2", "B2 (Car)"
        C1 = "C1", "C1 (Medium Truck)"
        C = "C", "C (Heavy Truck)"
        D = "D", "D (Bus)"
        E = "E", "E (Trailer)"
        F = "F", "F (Agricultural)"
        G = "G", "G (Special)"

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="lessons")
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="lessons",
    )
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="instructed_lessons",
    )
    branch = models.ForeignKey(
        "schools.Branch",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="lessons",
    )
    vehicle = models.ForeignKey(
        "vehicles.Vehicle",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="lessons",
    )
    class_types = models.CharField(
        max_length=100,
        blank=True,
        help_text="Driving class types for this lesson (comma-separated, e.g., A1,B2)"
    )
    scheduled_at = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(default=60)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)
    completion_notes = models.TextField(blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f"{self.course.name} - {self.student.username} - {self.scheduled_at}"
    
    def set_class_types(self, class_types_list):
        """Set class types from a list of class type strings"""
        self.class_types = ','.join(class_types_list) if class_types_list else ''
    
    def get_class_types_list(self):
        """Get class types as a list"""
        return [ct.strip() for ct in self.class_types.split(',') if ct.strip()] if self.class_types else []
    
    def get_class_types_display(self):
        """Get formatted display of class types"""
        class_types = self.get_class_types_list()
        if not class_types:
            return "None"
        return ', '.join([dict(self.ClassType.choices).get(ct, ct) for ct in class_types])


class Attendance(models.Model):
    class Status(models.TextChoices):
        PRESENT = "present", "Present"
        ABSENT = "absent", "Absent"

    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="attendance_records")
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="attendance_records",
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PRESENT)
    marked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("lesson", "student")

    def __str__(self) -> str:
        return f"{self.lesson} - {self.student} - {self.status}"
