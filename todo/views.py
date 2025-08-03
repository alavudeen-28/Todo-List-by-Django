"""
Advanced views with full CRUD functionality and features
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import login
from django.contrib import messages
from django.views.generic import (
    ListView, CreateView, UpdateView, DeleteView, DetailView
)
from django.urls import reverse_lazy
from django.db.models import Q, Count
from django.http import JsonResponse
from django.utils import timezone
from datetime import timedelta

from .models import Task, Category, TaskComment
from .forms import (
    TaskForm, CustomUserCreationForm, CategoryForm, 
    TaskFilterForm, TaskCommentForm
)


class DashboardView(LoginRequiredMixin, ListView):
    """Main dashboard with task overview and statistics"""
    model = Task
    template_name = 'todo/dashboard.html'
    context_object_name = 'recent_tasks'
    paginate_by = 5
    
    def get_queryset(self):
        return Task.objects.filter(
            user=self.request.user
        ).select_related('category')[:5]
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_tasks = Task.objects.filter(user=self.request.user)
        
        # Statistics
        context.update({
            'total_tasks': user_tasks.count(),
            'completed_tasks': user_tasks.filter(status='completed').count(),
            'pending_tasks': user_tasks.filter(status='pending').count(),
            'in_progress_tasks': user_tasks.filter(status='in_progress').count(),
            'overdue_tasks': user_tasks.filter(
                due_date__lt=timezone.now(),
                status__in=['pending', 'in_progress']
            ).count(),
            'today_tasks': user_tasks.filter(
                due_date__date=timezone.now().date()
            ).count(),
            'upcoming_tasks': user_tasks.filter(
                due_date__gte=timezone.now(),
                due_date__lte=timezone.now() + timedelta(days=7),
                status__in=['pending', 'in_progress']
            )[:5],
            'categories': Category.objects.filter(user=self.request.user).annotate(
                task_count=Count('tasks')
            )[:5],
        })
        
        # Calculate completion rate
        if context['total_tasks'] > 0:
            context['completion_rate'] = int(
                (context['completed_tasks'] / context['total_tasks']) * 100
            )
        else:
            context['completion_rate'] = 0
            
        return context


class TaskListView(LoginRequiredMixin, ListView):
    """Advanced task list with filtering and sorting"""
    model = Task
    template_name = 'todo/task_list.html'
    context_object_name = 'tasks'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = Task.objects.filter(
            user=self.request.user
        ).select_related('category')
        
        # Apply filters
        form = TaskFilterForm(self.request.GET, user=self.request.user)
        if form.is_valid():
            # Search
            search = form.cleaned_data.get('search')
            if search:
                queryset = queryset.filter(
                    Q(title__icontains=search) |
                    Q(description__icontains=search) |
                    Q(tags__icontains=search)
                )
            
            # Category filter
            category = form.cleaned_data.get('category')
            if category:
                queryset = queryset.filter(category=category)
            
            # Priority filter
            priority = form.cleaned_data.get('priority')
            if priority:
                queryset = queryset.filter(priority=priority)
            
            # Status filter
            status = form.cleaned_data.get('status')
            if status:
                queryset = queryset.filter(status=status)
            
            # Sort
            sort_by = form.cleaned_data.get('sort_by')
            if sort_by:
                queryset = queryset.order_by(sort_by)
        
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filter_form'] = TaskFilterForm(
            self.request.GET, 
            user=self.request.user
        )
        context['categories'] = Category.objects.filter(
            user=self.request.user
        ).annotate(task_count=Count('tasks'))
        return context


class TaskDetailView(LoginRequiredMixin, DetailView):
    """Detailed task view with comments"""
    model = Task
    template_name = 'todo/task_detail.html'
    context_object_name = 'task'
    
    def get_queryset(self):
        return Task.objects.filter(user=self.request.user)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['comments'] = self.object.comments.all()
        context['comment_form'] = TaskCommentForm()
        return context
    
    def post(self, request, *args, **kwargs):
        """Handle comment submission"""
        self.object = self.get_object()
        form = TaskCommentForm(request.POST)
        
        if form.is_valid():
            comment = form.save(commit=False)
            comment.task = self.object
            comment.user = request.user
            comment.save()
            messages.success(request, 'Comment added successfully!')
            return redirect('task-detail', pk=self.object.pk)
        
        context = self.get_context_data()
        context['comment_form'] = form
        return render(request, self.template_name, context)


class TaskCreateView(LoginRequiredMixin, CreateView):
    """Create new task"""
    model = Task
    form_class = TaskForm
    template_name = 'todo/task_form.html'
    success_url = reverse_lazy('task-list')
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, 'Task created successfully!')
        return super().form_valid(form)


class TaskUpdateView(LoginRequiredMixin, UpdateView):
    """Update existing task"""
    model = Task
    form_class = TaskForm
    template_name = 'todo/task_form.html'
    success_url = reverse_lazy('task-list')
    
    def get_queryset(self):
        return Task.objects.filter(user=self.request.user)
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs
    
    def form_valid(self, form):
        messages.success(self.request, 'Task updated successfully!')
        return super().form_valid(form)


class TaskDeleteView(LoginRequiredMixin, DeleteView):
    """Delete task"""
    model = Task
    template_name = 'todo/task_confirm_delete.html'
    success_url = reverse_lazy('task-list')
    
    def get_queryset(self):
        return Task.objects.filter(user=self.request.user)
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Task deleted successfully!')
        return super().delete(request, *args, **kwargs)


# Category Views
class CategoryListView(LoginRequiredMixin, ListView):
    """List user categories"""
    model = Category
    template_name = 'todo/category_list.html'
    context_object_name = 'categories'
    
    def get_queryset(self):
        return Category.objects.filter(
            user=self.request.user
        ).annotate(task_count=Count('tasks'))


class CategoryCreateView(LoginRequiredMixin, CreateView):
    """Create new category"""
    model = Category
    form_class = CategoryForm
    template_name = 'todo/category_form.html'
    success_url = reverse_lazy('category-list')
    
    def form_valid(self, form):
        form.instance.user = self.request.user
        messages.success(self.request, 'Category created successfully!')
        return super().form_valid(form)


class CategoryUpdateView(LoginRequiredMixin, UpdateView):
    """Update existing category"""
    model = Category
    form_class = CategoryForm
    template_name = 'todo/category_form.html'
    success_url = reverse_lazy('category-list')
    
    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)
    
    def form_valid(self, form):
        messages.success(self.request, 'Category updated successfully!')
        return super().form_valid(form)


class CategoryDeleteView(LoginRequiredMixin, DeleteView):
    """Delete category"""
    model = Category
    template_name = 'todo/category_confirm_delete.html'
    success_url = reverse_lazy('category-list')
    
    def get_queryset(self):
        return Category.objects.filter(user=self.request.user)
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Category deleted successfully!')
        return super().delete(request, *args, **kwargs)


# AJAX Views
@login_required
def toggle_task_status(request, pk):
    """AJAX view to toggle task status"""
    if request.method == 'POST':
        task = get_object_or_404(Task, pk=pk, user=request.user)
        
        if task.status == 'completed':
            task.status = 'pending'
            task.completed_at = None
        else:
            task.status = 'completed'
            task.completed_at = timezone.now()
        
        task.save()
        
        return JsonResponse({
            'success': True,
            'status': task.status,
            'completed_at': task.completed_at.isoformat() if task.completed_at else None
        })
    
    return JsonResponse({'success': False})


@login_required
def quick_add_task(request):
    """Quick task creation via AJAX"""
    if request.method == 'POST':
        title = request.POST.get('title')
        if title:
            task = Task.objects.create(
                title=title,
                user=request.user,
                priority='medium',
                status='pending'
            )
            return JsonResponse({
                'success': True,
                'task_id': task.id,
                'task_title': task.title
            })
    
    return JsonResponse({'success': False})


# Authentication Views
def signup_view(request):
    """User registration view"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome {user.first_name}! Your account has been created.')
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'registration/signup.html', {'form': form})
