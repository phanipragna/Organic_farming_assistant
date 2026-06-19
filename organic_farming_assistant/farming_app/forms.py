from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import SoilRecord, ReadinessAssessment, UserProfile

class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

class UserLoginForm(forms.Form):
    username = forms.CharField(max_length=100)
    password = forms.CharField(widget=forms.PasswordInput)

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ('farm_size', 'state')
        widgets = {
            'farm_size': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'state': forms.TextInput(attrs={'class': 'form-control'}),
        }

class SoilAnalysisForm(forms.ModelForm):
    class Meta:
        model = SoilRecord
        fields = ('soil_ph', 'nitrogen', 'phosphorus', 'potassium', 'organic_carbon')
        widgets = {
            'soil_ph': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0', 'max': '14'}),
            'nitrogen': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'phosphorus': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'potassium': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'organic_carbon': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }

class ReadinessAssessmentForm(forms.ModelForm):
    class Meta:
        model = ReadinessAssessment
        fields = ('chemical_fertilizer_usage',)
        widgets = {
            'chemical_fertilizer_usage': forms.Select(attrs={'class': 'form-control'}),
        }