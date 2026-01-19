from django import forms
from .models import Branch, DrivingSchool
from users.models import User

class BranchForm(forms.ModelForm):
    class Meta:
        model = Branch
        fields = ['name', 'school', 'manager', 'address', 'phone', 'is_active']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'school': forms.Select(attrs={'class': 'form-control'}),
            'manager': forms.Select(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Filter schools based on user role
        if user:
            if user.is_super_admin():
                # Super admin can see all schools
                self.fields['school'].queryset = DrivingSchool.objects.all()
            elif user.is_school_admin() and user.school:
                # School admin can only see their school
                self.fields['school'].queryset = DrivingSchool.objects.filter(pk=user.school.pk)
                self.fields['school'].initial = user.school
                self.fields['school'].widget.attrs['readonly'] = True
            elif user.is_branch_manager() and user.branch:
                # Branch manager can only see their school
                self.fields['school'].queryset = DrivingSchool.objects.filter(pk=user.branch.school.pk)
                self.fields['school'].initial = user.branch.school
                self.fields['school'].widget.attrs['readonly'] = True
            else:
                # No access to schools
                self.fields['school'].queryset = DrivingSchool.objects.none()
        
        # Filter managers based on selected school
        if self.instance and self.instance.pk and self.instance.school:
            self.fields['manager'].queryset = User.objects.filter(
                role__in=[User.Role.SCHOOL_ADMIN, User.Role.BRANCH_MANAGER],
                school=self.instance.school
            )
        else:
            self.fields['manager'].queryset = User.objects.none()

    def clean(self):
        cleaned_data = super().clean()
        school = cleaned_data.get('school')
        manager = cleaned_data.get('manager')
        
        if manager and school:
            # Ensure manager belongs to the selected school
            if manager.school != school:
                raise forms.ValidationError("Manager must belong to the selected school.")
        
        return cleaned_data
