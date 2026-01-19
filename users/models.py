from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        SUPER_ADMIN = "super_admin", "Super Admin"
        SCHOOL_ADMIN = "school_admin", "School Admin"
        BRANCH_MANAGER = "branch_manager", "Branch Manager"
        INSTRUCTOR = "instructor", "Instructor"
        STUDENT = "student", "Student"

    role = models.CharField(max_length=32, choices=Role.choices, default=Role.STUDENT)
    phone_number = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text="User's phone number"
    )

    school = models.ForeignKey(
        "schools.DrivingSchool",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users",
    )

    branch = models.ForeignKey(
        "schools.Branch",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users",
    )
    
    profile_picture = models.ImageField(
        upload_to='profile_pics/',
        null=True,
        blank=True,
        help_text="User's profile picture"
    )
    
    class_types = models.CharField(
        max_length=100,
        blank=True,
        help_text="Driving class types for student (comma-separated, e.g., A1,B2)"
    )

    # --------------------------
    # METHODS BELOW
    # --------------------------

    def get_full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username

    def get_role_display(self):
        return dict(self.Role.choices).get(self.role, "Unknown")

    def is_super_admin(self) -> bool:
        return self.role == self.Role.SUPER_ADMIN

    def is_school_admin(self) -> bool:
        return self.role == self.Role.SCHOOL_ADMIN

    def is_branch_manager(self) -> bool:
        return self.role == self.Role.BRANCH_MANAGER

    def is_instructor(self) -> bool:
        return self.role == self.Role.INSTRUCTOR

    def is_student(self) -> bool:
        return self.role == self.Role.STUDENT
    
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
        
        # Import here to avoid circular imports
        from courses.models import Lesson
        return ', '.join([dict(Lesson.ClassType.choices).get(ct, ct) for ct in class_types])
