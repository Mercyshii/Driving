from django.conf import settings
from django.db import models


class Vehicle(models.Model):
    school = models.ForeignKey(
        "schools.DrivingSchool",
        on_delete=models.CASCADE,
        related_name="vehicles",
    )
    branch = models.ForeignKey(
        "schools.Branch",
        on_delete=models.CASCADE,
        related_name="vehicles",
    )
    plate_number = models.CharField(max_length=50, unique=True)
    make = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    year = models.PositiveIntegerField()
    transmission = models.CharField(max_length=50, blank=True)
    fuel_type = models.CharField(max_length=50, blank=True)
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_vehicles",
    )
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return f"{self.plate_number} - {self.make} {self.model}"
