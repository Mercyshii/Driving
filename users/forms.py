from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.core.exceptions import ValidationError

from .models import User


class ClassTypesCheckboxSelectMultiple(forms.CheckboxSelectMultiple):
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


class UserForm(forms.ModelForm):
    password1 = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        required=False,
        help_text="Leave blank to keep current password"
    )
    password2 = forms.CharField(
        label="Password confirmation",
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        strip=False,
        required=False,
        help_text="Enter the same password as before, for verification."
    )

    class Meta:
        model = User
        fields = [
            'username', 'email', 'first_name', 'last_name', 
            'phone_number', 'role', 'school', 'branch', 'class_types', 'is_active'
        ]
        widgets = {
            'role': forms.Select(attrs={'class': 'form-control'}),
            'school': forms.Select(attrs={'class': 'form-control'}),
            'branch': forms.Select(attrs={'class': 'form-control'}),
            'class_types': ClassTypesCheckboxSelectMultiple(
                choices=[
                    ('A1', 'A1 (Motorcycle)'),
                    ('A2', 'A2 (Motorcycle)'),
                    ('A3', 'A3 (Motorcycle)'),
                    ('B1', 'B1 (Light Vehicle)'),
                    ('B2', 'B2 (Car)'),
                    ('C1', 'C1 (Medium Truck)'),
                    ('C', 'C (Heavy Truck)'),
                    ('D', 'D (Bus)'),
                    ('E', 'E (Trailer)'),
                    ('F', 'F (Agricultural)'),
                    ('G', 'G (Special)'),
                ],
                attrs={'class': 'form-check-input'}
            ),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set required fields
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True
        self.fields['email'].required = True
        
        # Only show class_types field for students
        if self.instance and self.instance.role != User.Role.STUDENT:
            self.fields['class_types'].widget = forms.HiddenInput()
        
        # Add Bootstrap classes to all fields
        for field_name, field in self.fields.items():
            if field_name not in ['is_active', 'password1', 'password2', 'class_types']:  # Skip checkbox, password, and class_types fields
                field.widget.attrs['class'] = field.widget.attrs.get('class', '') + ' form-control'

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if self.instance and self.instance.username == username:
            return username  # Skip validation if username hasn't changed
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("A user with that username already exists.")
        return username

    def clean_phone_number(self):
        phone_number = self.cleaned_data.get('phone_number')
        if phone_number and not phone_number.isdigit():
            raise ValidationError('Phone number should contain only digits.')
        return phone_number

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 or password2:
            if password1 != password2:
                self.add_error('password2', "The two password fields didn't match.")
        
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get("password1")
        if password:
            user.set_password(password)
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'email', 
            'phone_number'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set required fields
        self.fields['first_name'].required = True
        self.fields['last_name'].required = True
        self.fields['email'].required = True
        
        # Add Bootstrap classes to all fields
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = field.widget.attrs.get('class', '') + ' form-control'

    def clean_phone_number(self):
        phone_number = self.cleaned_data.get('phone_number', '')
        if phone_number and not phone_number.isdigit():
            raise ValidationError('Phone number should contain only digits.')
        return phone_number
