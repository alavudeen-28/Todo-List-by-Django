"""
Advanced forms with crispy forms and validation
"""
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Div, HTML, Field
from .models import Task, Category, TaskComment

class CustomUserCreationForm(UserCreationForm):
    """Enhanced user registration form"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            HTML('<div class="text-center mb-4"><h3 class="text-primary"><i class="fas fa-user-plus"></i> Create Account</h3></div>'),
            Row(
                Column('first_name', css_class='form-group col-md-6 mb-3'),
                Column('last_name', css_class='form-group col-md-6 mb-3'),
            ),
            Field('username', css_class='mb-3'),
            Field('email', css_class='mb-3'),
            Field('password1', css_class='mb-3'),
            Field('password2', css_class='mb-4'),
            Submit('submit', 'Create Account', css_class='btn btn-primary btn-lg w-100')
        )
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
        return user


class TaskForm(forms.ModelForm):
    """Advanced task form with all features"""
    
    class Meta:
        model = Task
        fields = [
            'title', 'description', 'category', 'priority', 'status',
            'due_date', 'estimated_duration', 'tags'
        ]
        widgets = {
            'due_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local', 'class': 'form-control'},
                format='%Y-%m-%dT%H:%M'
            ),
            'description': forms.Textarea(attrs={'rows': 4}),
            'tags': forms.TextInput(attrs={'placeholder': 'Enter tags separated by commas'}),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user:
            self.fields['category'].queryset = Category.objects.filter(user=user)
            self.fields['category'].empty_label = "Select Category (Optional)"
        
        self.helper = FormHelper()
        self.helper.layout = Layout(
            HTML('<div class="card"><div class="card-body">'),
            Field('title', css_class='mb-3'),
            Field('description', css_class='mb-3'),
            Row(
                Column('category', css_class='form-group col-md-6 mb-3'),
                Column('priority', css_class='form-group col-md-6 mb-3'),
            ),
            Row(
                Column('status', css_class='form-group col-md-6 mb-3'),
                Column('due_date', css_class='form-group col-md-6 mb-3'),
            ),
            Row(
                Column('estimated_duration', css_class='form-group col-md-6 mb-3'),
                Column('tags', css_class='form-group col-md-6 mb-3'),
            ),
            HTML('</div></div>'),
            Div(
                Submit('submit', 'Save Task', css_class='btn btn-primary me-2'),
                HTML('<a href="{% url \'task-list\' %}" class="btn btn-secondary">Cancel</a>'),
                css_class='d-flex justify-content-end mt-3'
            )
        )


class CategoryForm(forms.ModelForm):
    """Form for creating/editing categories"""
    
    class Meta:
        model = Category
        fields = ['name', 'color', 'icon']
        widgets = {
            'color': forms.TextInput(attrs={'type': 'color', 'class': 'form-control form-control-color'}),
            'icon': forms.TextInput(attrs={'placeholder': 'e.g., fas fa-home, fas fa-work'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Field('name', css_class='mb-3'),
            Row(
                Column('color', css_class='form-group col-md-6 mb-3'),
                Column('icon', css_class='form-group col-md-6 mb-3'),
            ),
            Submit('submit', 'Save Category', css_class='btn btn-success')
        )


class TaskFilterForm(forms.Form):
    """Advanced filtering form"""
    SORT_CHOICES = [
        ('created_at', 'Date Created'),
        ('-created_at', 'Date Created (Newest)'),
        ('due_date', 'Due Date'),
        ('-due_date', 'Due Date (Latest)'),
        ('priority', 'Priority'),
        ('title', 'Title (A-Z)'),
        ('-title', 'Title (Z-A)'),
    ]
    
    search = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'placeholder': 'Search tasks...',
            'class': 'form-control'
        })
    )
    category = forms.ModelChoiceField(
        queryset=Category.objects.none(),
        required=False,
        empty_label="All Categories"
    )
    priority = forms.ChoiceField(
        choices=[('', 'All Priorities')] + Task.PRIORITY_CHOICES,
        required=False
    )
    status = forms.ChoiceField(
        choices=[('', 'All Status')] + Task.STATUS_CHOICES,
        required=False
    )
    sort_by = forms.ChoiceField(
        choices=SORT_CHOICES,
        required=False,
        initial='-created_at'
    )
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user:
            self.fields['category'].queryset = Category.objects.filter(user=user)


class TaskCommentForm(forms.ModelForm):
    """Form for adding comments to tasks"""
    
    class Meta:
        model = TaskComment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Add a comment...',
                'class': 'form-control'
            })
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            Field('content'),
            Submit('submit', 'Add Comment', css_class='btn btn-primary btn-sm mt-2')
        )
