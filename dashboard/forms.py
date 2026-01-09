from django import forms
from .models import Notes, Homework,Todo,User
from django.contrib.auth.forms import UserCreationForm


class NotesForm(forms.ModelForm):
    class Meta:
        model = Notes
        fields = ['title', 'description']

class DateInput(forms.DateInput):
    input_type = 'date'

class HomeworkForm(forms.ModelForm):
    class Meta:
        model = Homework
        widgets = {'due': DateInput()}
        fields = ['subject', 'title', 'description', 'due', 'is_finished']

# This stays here. Do NOT move it to models.py
class DashboardForm(forms.Form):
    text = forms.CharField(max_length=100, label="Enter Your Search : ")


class TodoForm(forms.ModelForm):
    class Meta:
        model = Todo
        fields = ['title', 'is_finished']


class ConversionForm(forms.Form):
    CHOICES = [('length', 'Length'), ('mass', 'Mass')]
    measurement = forms.ChoiceField(choices=CHOICES, widget=forms.RadioSelect)

class ConversionLengthForm(forms.Form):
    CHOICES = [('yard', 'Yard'), ('foot', 'Foot'), ('centimeter', 'Centimeter'), ('meter', 'Meter')]
    input = forms.CharField(required=False, widget=forms.TextInput(attrs={'type': 'number', 'placeholder': 'Enter the Number', 'class': 'form-control'}))
    measure1 = forms.ChoiceField(choices=CHOICES, widget=forms.Select(attrs={'class': 'form-select'}))
    measure2 = forms.ChoiceField(choices=CHOICES, widget=forms.Select(attrs={'class': 'form-select'}))

class ConversionMassForm(forms.Form):
    CHOICES = [('pound', 'Pound'), ('kilogram', 'Kilogram')]
    input = forms.CharField(required=False, widget=forms.TextInput(attrs={'type': 'number', 'placeholder': 'Enter the Number', 'class': 'form-control'}))
    measure1 = forms.ChoiceField(choices=CHOICES, widget=forms.Select(attrs={'class': 'form-select'}))
    measure2 = forms.ChoiceField(choices=CHOICES, widget=forms.Select(attrs={'class': 'form-select'}))


class UserRegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username','password1','password2']

