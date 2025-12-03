from django.conf import settings
from django.db import models


class Exam(models.Model):
    class ExamType(models.TextChoices):
        THEORY = "theory", "Theory"
        ROAD = "road", "Road Test"

    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        PASSED = "passed", "Passed"
        FAILED = "failed", "Failed"
        CANCELLED = "cancelled", "Cancelled"

    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="exams",
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="exams",
    )
    branch = models.ForeignKey(
        "schools.Branch",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="exams",
    )
    examiner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="examiner_exams",
    )
    exam_type = models.CharField(max_length=20, choices=ExamType.choices, default=ExamType.THEORY)
    scheduled_at = models.DateTimeField()
    result_status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)
    score = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"{self.student} - {self.exam_type} - {self.scheduled_at}"
