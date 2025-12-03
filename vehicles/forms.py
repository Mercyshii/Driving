from django import forms
from .models import Vehicle
from users.models import User

class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = [
            'school', 'branch', 'plate_number', 'make', 'model', 
            'year', 'transmission', 'fuel_type', 'instructor', 'is_active'
        ]
        widgets = {
            'year': forms.NumberInput(attrs={'min': 1900, 'max': 2100}),
            'transmission': forms.Select(attrs={'class': 'form-select'}),
            'fuel_type': forms.Select(attrs={'class': 'form-select'}),
            'instructor': forms.Select(attrs={'class': 'form-select'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user:
            if user.is_school_admin():
                self.fields['school'].queryset = self.fields['school'].queryset.filter(pk=user.school_id)
                self.fields['branch'].queryset = self.fields['branch'].queryset.filter(school=user.school)
            elif user.is_branch_manager():
                self.fields['school'].queryset = self.fields['school'].queryset.filter(pk=user.school_id)
                self.fields['branch'].queryset = self.fields['branch'].queryset.filter(pk=user.branch_id)
                self.fields['instructor'].queryset = self.fields['instructor'].queryset.filter(
                    branch=user.branch, 
                    role=User.Role.INSTRUCTOR
                )
