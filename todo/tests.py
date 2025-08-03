"""
Comprehensive test cases for the Todo app
"""
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from .models import Task, Category, TaskComment


class TaskModelTest(TestCase):
    """Test cases for Task model"""
    
    def setUp(self):
        """Set up test data"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = Category.objects.create(
            name='Test Category',
            color='#007bff',
            icon='fas fa-test',
            user=self.user
        )
        self.task = Task.objects.create(
            title='Test Task',
            description='Test description',
            user=self.user,
            category=self.category,
            priority='medium'
        )
    
    def test_task_creation(self):
        """Test task creation"""
        self.assertEqual(self.task.title, 'Test Task')
        self.assertEqual(self.task.user, self.user)
        self.assertEqual(self.task.priority, 'medium')
        self.assertEqual(self.task.status, 'pending')
        self.assertFalse(self.task.is_completed)
    
    def test_task_str_method(self):
        """Test task string representation"""
        self.assertEqual(str(self.task), 'Test Task')
    
    def test_task_is_overdue(self):
        """Test overdue task detection"""
        # Task with past due date
        past_date = timezone.now() - timedelta(days=1)
        self.task.due_date = past_date
        self.task.save()
        self.assertTrue(self.task.is_overdue)
        
        # Completed task should not be overdue
        self.task.status = 'completed'
        self.task.save()
        self.assertFalse(self.task.is_overdue)
    
    def test_task_completion(self):
        """Test task completion"""
        self.task.status = 'completed'
        self.task.save()
        self.assertTrue(self.task.is_completed)
        self.assertIsNotNone(self.task.completed_at)
    
    def test_task_priority_class(self):
        """Test priority CSS class property"""
        self.task.priority = 'high'
        self.assertEqual(self.task.priority_class, 'text-danger')
        
        self.task.priority = 'low'
        self.assertEqual(self.task.priority_class, 'text-success')


class CategoryModelTest(TestCase):
    """Test cases for Category model"""
    
    def setUp(self):
        """Set up test data"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = Category.objects.create(
            name='Work',
            color='#007bff',
            icon='fas fa-briefcase',
            user=self.user
        )
    
    def test_category_creation(self):
        """Test category creation"""
        self.assertEqual(self.category.name, 'Work')
        self.assertEqual(self.category.color, '#007bff')
        self.assertEqual(self.category.user, self.user)
    
    def test_category_str_method(self):
        """Test category string representation"""
        self.assertEqual(str(self.category), 'Work')


class TaskViewTest(TestCase):
    """Test cases for Task views"""
    
    def setUp(self):
        """Set up test data"""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = Category.objects.create(
            name='Test Category',
            color='#007bff',
            icon='fas fa-test',
            user=self.user
        )
        self.task = Task.objects.create(
            title='Test Task',
            description='Test description',
            user=self.user,
            category=self.category
        )
    
    def test_dashboard_view_requires_login(self):
        """Test dashboard requires authentication"""
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, '/accounts/login/?next=/')
    
    def test_dashboard_view_authenticated(self):
        """Test dashboard with authenticated user"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dashboard')
        self.assertContains(response, self.task.title)
    
    def test_task_list_view(self):
        """Test task list view"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('task-list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.task.title)
    
    def test_task_create_view(self):
        """Test task creation view"""
        self.client.login(username='testuser', password='testpass123')
        
        # GET request
        response = self.client.get(reverse('task-create'))
        self.assertEqual(response.status_code, 200)
        
        # POST request
        data = {
            'title': 'New Test Task',
            'description': 'New test description',
            'priority': 'high',
            'status': 'pending'
        }
        response = self.client.post(reverse('task-create'), data)
        self.assertEqual(response.status_code, 302)  # Redirect after creation
        
        # Check if task was created
        self.assertTrue(Task.objects.filter(title='New Test Task').exists())
    
    def test_task_update_view(self):
        """Test task update view"""
        self.client.login(username='testuser', password='testpass123')
        
        data = {
            'title': 'Updated Task Title',
            'description': 'Updated description',
            'priority': 'high',
            'status': 'in_progress'
        }
        response = self.client.post(
            reverse('task-update', kwargs={'pk': self.task.pk}), 
            data
        )
        self.assertEqual(response.status_code, 302)
        
        # Check if task was updated
        updated_task = Task.objects.get(pk=self.task.pk)
        self.assertEqual(updated_task.title, 'Updated Task Title')
        self.assertEqual(updated_task.status, 'in_progress')
    
    def test_task_delete_view(self):
        """Test task deletion view"""
        self.client.login(username='testuser', password='testpass123')
        
        response = self.client.post(
            reverse('task-delete', kwargs={'pk': self.task.pk})
        )
        self.assertEqual(response.status_code, 302)
        
        # Check if task was deleted
        self.assertFalse(Task.objects.filter(pk=self.task.pk).exists())
    
    def test_user_can_only_access_own_tasks(self):
        """Test user isolation - users can only access their own tasks"""
        # Create another user and task
        other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='otherpass123'
        )
        other_task = Task.objects.create(
            title='Other User Task',
            user=other_user
        )
        
        # Login as first user
        self.client.login(username='testuser', password='testpass123')
        
        # Try to access other user's task
        response = self.client.get(
            reverse('task-detail', kwargs={'pk': other_task.pk})
        )
        self.assertEqual(response.status_code, 404)  # Should not be found


class AjaxViewTest(TestCase):
    """Test cases for AJAX views"""
    
    def setUp(self):
        """Set up test data"""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.task = Task.objects.create(
            title='Test Task',
            user=self.user,
            status='pending'
        )
    
    def test_toggle_task_status(self):
        """Test AJAX task status toggle"""
        self.client.login(username='testuser', password='testpass123')
        
        response = self.client.post(
            reverse('toggle-task-status', kwargs={'pk': self.task.pk}),
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(response.status_code, 200)
        
        # Check if task status was toggled
        updated_task = Task.objects.get(pk=self.task.pk)
        self.assertEqual(updated_task.status, 'completed')
    
    def test_quick_add_task(self):
        """Test AJAX quick task addition"""
        self.client.login(username='testuser', password='testpass123')
        
        response = self.client.post(
            reverse('quick-add-task'),
            {'title': 'Quick Task'},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        self.assertEqual(response.status_code, 200)
        
        # Check if task was created
        self.assertTrue(Task.objects.filter(title='Quick Task').exists())


class AuthenticationTest(TestCase):
    """Test cases for authentication"""
    
    def setUp(self):
        """Set up test data"""
        self.client = Client()
    
    def test_signup_view(self):
        """Test user registration"""
        data = {
            'username': 'newuser',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'newuser@example.com',
            'password1': 'complexpassword123',
            'password2': 'complexpassword123'
        }
        response = self.client.post(reverse('signup'), data)
        self.assertEqual(response.status_code, 302)  # Redirect after signup
        
        # Check if user was created
        self.assertTrue(User.objects.filter(username='newuser').exists())
    
    def test_login_view(self):
        """Test user login"""
        user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        response = self.client.post(reverse('login'), data)
        self.assertEqual(response.status_code, 302)  # Redirect after login


class FilterAndSearchTest(TestCase):
    """Test cases for filtering and search functionality"""
    
    def setUp(self):
        """Set up test data"""
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.category = Category.objects.create(
            name='Work',
            user=self.user
        )
        
        # Create test tasks
        Task.objects.create(
            title='Work Task',
            description='Important work task',
            user=self.user,
            category=self.category,
            priority='high',
            status='pending'
        )
        Task.objects.create(
            title='Personal Task',
            description='Personal task',
            user=self.user,
            priority='low',
            status='completed'
        )
    
    def test_search_functionality(self):
        """Test task search"""
        self.client.login(username='testuser', password='testpass123')
        
        response = self.client.get(reverse('task-list'), {'search': 'work'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Work Task')
        self.assertNotContains(response, 'Personal Task')
    
    def test_priority_filter(self):
        """Test priority filtering"""
        self.client.login(username='testuser', password='testpass123')
        
        response = self.client.get(reverse('task-list'), {'priority': 'high'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Work Task')
        self.assertNotContains(response, 'Personal Task')
    
    def test_status_filter(self):
        """Test status filtering"""
        self.client.login(username='testuser', password='testpass123')
        
        response = self.client.get(reverse('task-list'), {'status': 'completed'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Personal Task')
        self.assertNotContains(response, 'Work Task')
    
    def test_category_filter(self):
        """Test category filtering"""
        self.client.login(username='testuser', password='testpass123')
        
        response = self.client.get(
            reverse('task-list'), 
            {'category': self.category.id}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Work Task')
        self.assertNotContains(response, 'Personal Task')
