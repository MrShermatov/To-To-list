from django import forms
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from django.contrib.auth.models import User
from .models import Task, Category, SubTask, Profile, Reminder


# ==================== AUTH FORMS ====================

class RegisterForm(UserCreationForm):
    """Ro'yxatdan o'tish formasi"""
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-input',
            'placeholder': 'Email manzilingiz',
            'style': 'padding-left: 40px;'
        })
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-input',
            'placeholder': 'Foydalanuvchi nomi',
            'style': 'padding-left: 40px;'
        })
        self.fields['password1'].widget.attrs.update({
            'class': 'form-input',
            'placeholder': 'Parol',
            'style': 'padding-left: 40px;'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'form-input',
            'placeholder': 'Parolni tasdiqlang',
            'style': 'padding-left: 40px;'
        })

# ==================== TASK FORMS ====================

class TaskForm(forms.ModelForm):
    """Vazifa yaratish/tahrirlash formasi"""
    class Meta:
        model = Task
        fields = ['title', 'description', 'priority', 'due_date', 'due_time', 'category', 'repeat']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Vazifa nomini kiriting...'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-textarea',
                'placeholder': 'Tavsif (ixtiyoriy)',
                'rows': 3
            }),
            'priority': forms.Select(attrs={
                'class': 'form-select'
            }),
            'due_date': forms.DateInput(attrs={
                'class': 'form-input',
                'type': 'date'
            }),
            'due_time': forms.TimeInput(attrs={
                'class': 'form-input',
                'type': 'time'
            }),
            'category': forms.Select(attrs={
                'class': 'form-select'
            }),
            'repeat': forms.Select(attrs={
                'class': 'form-select'
            }),
        }


class SubTaskForm(forms.ModelForm):
    """Kichik vazifa formasi"""
    class Meta:
        model = SubTask
        fields = ['title']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Kichik vazifa...'
            }),
        }


# ==================== CATEGORY FORMS ====================

class CategoryForm(forms.ModelForm):
    """Kategoriya formasi"""
    class Meta:
        model = Category
        fields = ['name', 'color', 'icon']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Kategoriya nomi'
            }),
            'color': forms.TextInput(attrs={
                'class': 'form-input',
                'type': 'color'
            }),
            'icon': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Ikonka (masalan: fa-home)'
            }),
        }


# ==================== PROFILE FORMS ====================

class ProfileForm(forms.ModelForm):
    """Profil tahrirlash formasi"""
    class Meta:
        model = Profile
        fields = ['avatar', 'phone', 'bio', 'theme', 'email_notifications']
        widgets = {
            'phone': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': '+998 90 123 45 67'
            }),
            'bio': forms.Textarea(attrs={
                'class': 'form-textarea',
                'placeholder': 'O\'zingiz haqingizda...',
                'rows': 3
            }),
            'theme': forms.Select(attrs={
                'class': 'form-select'
            }),
            'email_notifications': forms.CheckboxInput(attrs={
                'class': 'form-checkbox'
            }),
        }


class UserUpdateForm(forms.ModelForm):
    """Foydalanuvchi ma'lumotlarini yangilash formasi"""
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-input'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-input'
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Ism'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Familiya'
            }),
        }


# ==================== REMINDER FORMS ====================

class ReminderForm(forms.ModelForm):
    """Eslatma formasi"""
    class Meta:
        model = Reminder
        fields = ['remind_at', 'reminder_type']
        widgets = {
            'remind_at': forms.DateTimeInput(attrs={
                'class': 'form-input',
                'type': 'datetime-local'
            }),
            'reminder_type': forms.Select(attrs={
                'class': 'form-select'
            }),
        }


# ==================== SEARCH FORM ====================

class SearchForm(forms.Form):
    """Qidiruv formasi"""
    query = forms.CharField(
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-input',
            'placeholder': 'Qidirish...'
        })
    )
    category = forms.ModelChoiceField(
        queryset=Category.objects.none(),
        required=False,
        empty_label="Barcha kategoriyalar",
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    priority = forms.ChoiceField(
        choices=[('', 'Barcha muhimlik')] + Task.PRIORITY_CHOICES,
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    status = forms.ChoiceField(
        choices=[
            ('', 'Barchasi'),
            ('pending', 'Bajarilmagan'),
            ('completed', 'Bajarilgan'),
        ],
        required=False,
        widget=forms.Select(attrs={
            'class': 'form-select'
        })
    )
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-input',
            'type': 'date'
        })
    )
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-input',
            'type': 'date'
        })
    )

    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['category'].queryset = Category.objects.filter(user=user)