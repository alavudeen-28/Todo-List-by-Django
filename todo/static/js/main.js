/**
 * Main JavaScript file for Django Todo App
 * Provides enhanced interactivity and user experience
 */

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

/**
 * Main initialization function
 */
function initializeApp() {
    setupThemeToggle();
    setupTaskInteractions();
    setupFormEnhancements();
    setupNotifications();
    setupSearchAndFilters();
    setupKeyboardShortcuts();
    setupAnimations();
}

/**
 * Theme Toggle Functionality
 */
function setupThemeToggle() {
    const themeToggle = document.querySelector('.theme-toggle');
    if (!themeToggle) return;

    // Load saved theme
    const savedTheme = localStorage.getItem('theme') || 'light';
    setTheme(savedTheme);

    // Theme toggle event
    themeToggle.addEventListener('click', function() {
        const currentTheme = document.documentElement.getAttribute('data-bs-theme');
        const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        setTheme(newTheme);
    });
}

/**
 * Set theme and update UI
 */
function setTheme(theme) {
    document.documentElement.setAttribute('data-bs-theme', theme);
    localStorage.setItem('theme', theme);
    
    // Update theme toggle icon
    const icon = document.getElementById('theme-icon');
    if (icon) {
        icon.className = theme === 'dark' ? 'fas fa-sun' : 'fas fa-moon';
    }
    
    // Animate theme transition
    document.body.style.transition = 'background-color 0.3s ease, color 0.3s ease';
    setTimeout(() => {
        document.body.style.transition = '';
    }, 300);
}

/**
 * Task Interactions
 */
function setupTaskInteractions() {
    // Task completion toggle
    setupTaskToggle();
    
    // Quick add task
    setupQuickAddTask();
    
    // Task card hover effects
    setupTaskCardEffects();
}

/**
 * AJAX Task Status Toggle
 */
function setupTaskToggle() {
    const taskCheckboxes = document.querySelectorAll('input[type="checkbox"][onchange*="toggleTaskStatus"]');
    
    taskCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function(e) {
            e.preventDefault();
            const taskId = this.getAttribute('onchange').match(/\d+/)[0];
            toggleTaskStatusAjax(taskId, this);
        });
    });
}

/**
 * AJAX function to toggle task status
 */
function toggleTaskStatusAjax(taskId, checkbox) {
    const originalState = checkbox.checked;
    
    // Add loading state
    checkbox.disabled = true;
    const taskCard = checkbox.closest('.task-card');
    if (taskCard) {
        taskCard.classList.add('loading');
    }
    
    fetch(`/ajax/toggle-task/${taskId}/`, {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'Content-Type': 'application/json',
        },
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update UI based on new status
            updateTaskUI(taskId, data.status, taskCard);
            showNotification('Task updated successfully!', 'success');
        } else {
            // Revert checkbox state
            checkbox.checked = originalState;
            showNotification('Failed to update task. Please try again.', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        checkbox.checked = originalState;
        showNotification('An error occurred. Please try again.', 'error');
    })
    .finally(() => {
        checkbox.disabled = false;
        if (taskCard) {
            taskCard.classList.remove('loading');
        }
    });
}

/**
 * Update task UI after status change
 */
function updateTaskUI(taskId, status, taskCard) {
    if (!taskCard) return;
    
    const taskTitle = taskCard.querySelector('.task-title');
    const statusBadge = taskCard.querySelector('.badge');
    
    if (status === 'completed') {
        taskCard.classList.add('completed');
        if (taskTitle) {
            taskTitle.style.textDecoration = 'line-through';
        }
        if (statusBadge) {
            statusBadge.className = 'badge bg-success';
            statusBadge.textContent = 'Completed';
        }
    } else {
        taskCard.classList.remove('completed');
        if (taskTitle) {
            taskTitle.style.textDecoration = 'none';
        }
        if (statusBadge) {
            statusBadge.className = 'badge bg-secondary';
            statusBadge.textContent = 'Pending';
        }
    }
    
    // Add completion animation
    if (status === 'completed') {
        taskCard.style.animation = 'completionPulse 0.6s ease-out';
        setTimeout(() => {
            taskCard.style.animation = '';
        }, 600);
    }
}

/**
 * Quick Add Task Functionality
 */
function setupQuickAddTask() {
    const quickInput = document.getElementById('quick-task-input');
    const quickButton = document.querySelector('button[onclick="quickAddTask()"]');
    
    if (!quickInput) return;
    
    // Remove inline onclick and add proper event listener
    if (quickButton) {
        quickButton.removeAttribute('onclick');
        quickButton.addEventListener('click', handleQuickAddTask);
    }
    
    // Enter key handler
    quickInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            handleQuickAddTask();
        }
    });
    
    // Auto-focus and placeholder animation
    quickInput.addEventListener('focus', function() {
        this.parentElement.classList.add('focused');
    });
    
    quickInput.addEventListener('blur', function() {
        if (!this.value) {
            this.parentElement.classList.remove('focused');
        }
    });
}

/**
 * Handle quick task addition
 */
function handleQuickAddTask() {
    const input = document.getElementById('quick-task-input');
    const title = input.value.trim();
    
    if (!title) {
        input.focus();
        showNotification('Please enter a task title', 'warning');
        return;
    }
    
    // Add loading state
    input.disabled = true;
    const button = document.querySelector('button[onclick="quickAddTask()"]') || 
                   document.querySelector('button[data-action="quick-add"]');
    if (button) {
        button.disabled = true;
        button.innerHTML = '<i class="fas fa-spinner fa-spin"></i>';
    }
    
    fetch('/ajax/quick-add/', {
        method: 'POST',
        headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: `title=${encodeURIComponent(title)}`
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            input.value = '';
            showNotification('Task added successfully!', 'success');
            
            // Refresh the page after a short delay
            setTimeout(() => {
                window.location.reload();
            }, 1000);
        } else {
            showNotification('Failed to add task. Please try again.', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('An error occurred. Please try again.', 'error');
    })
    .finally(() => {
        input.disabled = false;
        if (button) {
            button.disabled = false;
            button.innerHTML = '<i class="fas fa-plus"></i>';
        }
    });
}

/**
 * Task Card Effects
 */
function setupTaskCardEffects() {
    const taskCards = document.querySelectorAll('.task-card');
    
    taskCards.forEach(card => {
        // Add hover effect
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-2px)';
            this.style.boxShadow = '0 0.5rem 1rem rgba(0,0,0,.15)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = '';
            this.style.boxShadow = '';
        });
        
        // Add click effect for better feedback
        card.addEventListener('mousedown', function() {
            this.style.transform = 'translateY(0px)';
        });
        
        card.addEventListener('mouseup', function() {
            this.style.transform = 'translateY(-2px)';
        });
    });
}

/**
 * Form Enhancements
 */
function setupFormEnhancements() {
    // Auto-resize textareas
    const textareas = document.querySelectorAll('textarea');
    textareas.forEach(textarea => {
        autoResizeTextarea(textarea);
        textarea.addEventListener('input', () => autoResizeTextarea(textarea));
    });
    
    // Form validation feedback
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
                showNotification('Please fill in all required fields correctly.', 'warning');
            }
            form.classList.add('was-validated');
        });
    });
    
    // Floating labels effect
    setupFloatingLabels();
}

/**
 * Auto-resize textarea
 */
function autoResizeTextarea(textarea) {
    textarea.style.height = 'auto';
    textarea.style.height = textarea.scrollHeight + 'px';
}

/**
 * Setup floating labels
 */
function setupFloatingLabels() {
    const inputs = document.querySelectorAll('.form-control, .form-select');
    
    inputs.forEach(input => {
        const label = document.querySelector(`label[for="${input.id}"]`);
        if (!label) return;
        
        // Check if input has value on load
        checkInputValue(input, label);
        
        // Add event listeners
        input.addEventListener('focus', () => {
            label.classList.add('focused');
        });
        
        input.addEventListener('blur', () => {
            checkInputValue(input, label);
        });
        
        input.addEventListener('input', () => {
            checkInputValue(input, label);
        });
    });
}

/**
 * Check input value for floating label
 */
function checkInputValue(input, label) {
    if (input.value || input === document.activeElement) {
        label.classList.add('focused');
    } else {
        label.classList.remove('focused');
    }
}

/**
 * Notification System
 */
function setupNotifications() {
    // Auto-hide alerts
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            fadeOutAlert(alert);
        }, 5000);
    });
}

/**
 * Show notification
 */
function showNotification(message, type = 'info') {
    const alertClass = `alert-${type === 'error' ? 'danger' : type}`;
    const iconClass = {
        'success': 'fas fa-check-circle',
        'error': 'fas fa-exclamation-triangle',
        'warning': 'fas fa-exclamation-circle',
        'info': 'fas fa-info-circle'
    }[type] || 'fas fa-info-circle';
    
    const alertHtml = `
        <div class="alert ${alertClass} alert-dismissible fade show" role="alert">
            <i class="${iconClass} me-2"></i>${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    // Insert at top of container
    const container = document.querySelector('.container');
    if (container) {
        const tempDiv = document.createElement('div');
        tempDiv.innerHTML = alertHtml;
        const alert = tempDiv.firstElementChild;
        
        container.insertBefore(alert, container.firstChild);
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            fadeOutAlert(alert);
        }, 5000);
    }
}

/**
 * Fade out alert
 */
function fadeOutAlert(alert) {
    if (alert && alert.parentNode) {
        alert.style.transition = 'opacity 0.3s ease';
        alert.style.opacity = '0';
        setTimeout(() => {
            if (alert.parentNode) {
                alert.parentNode.removeChild(alert);
            }
        }, 300);
    }
}

/**
 * Search and Filter Enhancements
 */
function setupSearchAndFilters() {
    const searchInput = document.querySelector('input[name="search"]');
    if (searchInput) {
        // Add search icon
        if (!searchInput.parentElement.querySelector('.search-icon')) {
            const icon = document.createElement('i');
            icon.className = 'fas fa-search search-icon';
            icon.style.cssText = 'position: absolute; right: 10px; top: 50%; transform: translateY(-50%); color: #6c757d; pointer-events: none; z-index: 10;';
            searchInput.parentElement.style.position = 'relative';
            searchInput.parentElement.appendChild(icon);
            searchInput.style.paddingRight = '35px';
        }
        
        // Debounced search
        let searchTimeout;
        searchInput.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                // Could implement real-time search here
                console.log('Searching for:', this.value);
            }, 300);
        });
    }
}

/**
 * Keyboard Shortcuts
 */
function setupKeyboardShortcuts() {
    document.addEventListener('keydown', function(e) {
        // Only handle shortcuts when not in an input field
        if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') {
            return;
        }
        
        // Ctrl/Cmd + N: New task
        if ((e.ctrlKey || e.metaKey) && e.key === 'n') {
            e.preventDefault();
            const newTaskBtn = document.querySelector('a[href*="task"][href*="create"]');
            if (newTaskBtn) {
                newTaskBtn.click();
            }
        }
        
        // Ctrl/Cmd + /: Focus search
        if ((e.ctrlKey || e.metaKey) && e.key === '/') {
            e.preventDefault();
            const searchInput = document.querySelector('input[name="search"]');
            if (searchInput) {
                searchInput.focus();
            }
        }
        
        // Escape: Clear search or close modals
        if (e.key === 'Escape') {
            const searchInput = document.querySelector('input[name="search"]');
            if (searchInput && searchInput === document.activeElement) {
                searchInput.blur();
            }
        }
    });
}

/**
 * Setup Animations
 */
function setupAnimations() {
    // Intersection Observer for fade-in animations
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    // Observe task cards and other elements
    const animatedElements = document.querySelectorAll('.task-card, .stat-card, .card');
    animatedElements.forEach(el => {
        observer.observe(el);
    });
    
    // Add CSS for fade-in animation
    if (!document.querySelector('#fade-in-styles')) {
        const style = document.createElement('style');
        style.id = 'fade-in-styles';
        style.textContent = `
            .fade-in {
                animation: fadeInUp 0.6s ease-out forwards;
            }
            
            @keyframes fadeInUp {
                from {
                    opacity: 0;
                    transform: translateY(30px);
                }
                to {
                    opacity: 1;
                    transform: translateY(0);
                }
            }
            
            @keyframes completionPulse {
                0% { transform: scale(1); }
                50% { transform: scale(1.05); background-color: rgba(25, 135, 84, 0.1); }
                100% { transform: scale(1); }
            }
        `;
        document.head.appendChild(style);
    }
}

/**
 * Utility Functions
 */

/**
 * Get CSRF token from cookies
 */
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

/**
 * Debounce function
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Format date relative to now
 */
function formatRelativeTime(date) {
    const now = new Date();
    const diff = now - date;
    const seconds = Math.floor(diff / 1000);
    const minutes = Math.floor(seconds / 60);
    const hours = Math.floor(minutes / 60);
    const days = Math.floor(hours / 24);
    
    if (days > 0) return `${days} day${days > 1 ? 's' : ''} ago`;
    if (hours > 0) return `${hours} hour${hours > 1 ? 's' : ''} ago`;
    if (minutes > 0) return `${minutes} minute${minutes > 1 ? 's' : ''} ago`;
    return 'Just now';
}

// Global functions for backward compatibility
window.toggleTaskStatus = function(taskId) {
    const checkbox = document.querySelector(`input[onchange*="${taskId}"]`);
    if (checkbox) {
        toggleTaskStatusAjax(taskId, checkbox);
    }
};

window.quickAddTask = handleQuickAddTask;
