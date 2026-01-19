from django import forms
from django.forms.models import inlineformset_factory
from django.forms.widgets import CheckboxSelectMultiple
from .models import Course, CourseDocument, Lesson


class ClassTypesCheckboxSelectMultiple(CheckboxSelectMultiple):
    """Custom widget for class types that handles comma-separated values"""
    
    def value_from_datadict(self, data, files, name):
        """Get values from form data and return as comma-separated string"""
        values = super().value_from_datadict(data, files, name)
        if values:
            return ','.join(values)
        return ''
    
    def format_value(self, value):
        """Format comma-separated string for display"""
        if not value:
            return []
        return [v.strip() for v in value.split(',') if v.strip()]


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['name', 'description', 'duration_hours', 'branch']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter course name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter course description'
            }),
            'duration_hours': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': 'Duration in hours'
            }),
            'branch': forms.Select(attrs={
                'class': 'form-select'
            }),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user:
            # Filter branches based on user role
            if user.is_school_admin():
                self.fields['branch'].queryset = self.fields['branch'].queryset.filter(school=user.school)
            elif user.is_branch_manager():
                # For branch managers, hide the branch field and set it automatically
                self.fields['branch'].widget = forms.HiddenInput()
                self.fields['branch'].initial = user.branch_id
                # Add a display field for the branch name (read-only)
                self.fields['branch_display'] = forms.CharField(
                    initial=user.branch.name,
                    disabled=True,
                    widget=forms.TextInput(attrs={
                        'class': 'form-control',
                        'readonly': True
                    }),
                    label='Branch'
                )
            elif user.is_super_admin:
                # Super admin can see all branches
                pass


class CourseDocumentForm(forms.ModelForm):
    class Meta:
        model = CourseDocument
        fields = ['title', 'file']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Document title'
            }),
            'file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.txt,.jpg,.jpeg,.png'
            }),
        }


CourseDocumentFormSet = inlineformset_factory(
    Course,
    CourseDocument,
    form=CourseDocumentForm,
    extra=3,
    can_delete=True,
    min_num=0,
    validate_min=True
)


class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['course', 'student', 'instructor', 'branch', 'vehicle', 'class_types', 'scheduled_at', 'duration_minutes', 'status', 'completion_notes']
        widgets = {
            'course': forms.Select(attrs={'class': 'form-select'}),
            'student': forms.Select(attrs={'class': 'form-select'}),
            'instructor': forms.Select(attrs={'class': 'form-select'}),
            'branch': forms.Select(attrs={'class': 'form-select'}),
            'vehicle': forms.Select(attrs={'class': 'form-select'}),
            'class_types': ClassTypesCheckboxSelectMultiple(
                choices=Lesson.ClassType.choices,
                attrs={'class': 'form-check-input'}
            ),
            'scheduled_at': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'duration_minutes': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '30',
                'max': '480',
                'placeholder': 'Duration in minutes'
            }),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'completion_notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Add notes about lesson completion...'
            }),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user:
            # Filter fields based on user role
            if user.is_school_admin():
                # Filter courses, students, instructors, branches, vehicles by school
                self.fields['course'].queryset = self.fields['course'].queryset.filter(school=user.school)
                self.fields['student'].queryset = self.fields['student'].queryset.filter(school=user.school)
                self.fields['instructor'].queryset = self.fields['instructor'].queryset.filter(school=user.school)
                self.fields['branch'].queryset = self.fields['branch'].queryset.filter(school=user.school)
                # Filter vehicles by school (assuming vehicles have school relationship)
            elif user.is_branch_manager():
                # Filter by branch
                self.fields['course'].queryset = self.fields['course'].queryset.filter(branch=user.branch)
                self.fields['student'].queryset = self.fields['student'].queryset.filter(branch=user.branch)
                self.fields['instructor'].queryset = self.fields['instructor'].queryset.filter(branch=user.branch)
                self.fields['branch'].queryset = self.fields['branch'].queryset.filter(id=user.branch_id)
                self.fields['branch'].initial = user.branch_id
                self.fields['branch'].widget.attrs['disabled'] = 'disabled'
                # Filter vehicles by branch
            elif user.is_instructor():
                # Instructors can only see their own assignments
                self.fields['instructor'].queryset = self.fields['instructor'].queryset.filter(id=user.id)
                self.fields['instructor'].initial = user.id
                self.fields['instructor'].widget.attrs['disabled'] = 'disabled'
                # Filter courses, students, branches by their assignments
                self.fields['course'].queryset = self.fields['course'].queryset.filter(branch=user.branch)
                self.fields['student'].queryset = self.fields['student'].queryset.filter(branch=user.branch)
                self.fields['branch'].queryset = self.fields['branch'].queryset.filter(id=user.branch_id)
                self.fields['branch'].initial = user.branch_id
                self.fields['branch'].widget.attrs['disabled'] = 'disabled'
