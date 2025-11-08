/**
 * Autonomous Personal Organizer - Enhanced JavaScript
 * Adds: Search, pagination, undo, keyboard shortcuts, better UX
 */

// ============================================================================
// State Management
// ============================================================================

const appState = {
    tasks: [],
    currentPage: 1,
    totalPages: 1,
    searchTerm: '',
    filters: {
        priority: null,
        category: null,
        completed: null
    },
    sortBy: 'start_time',
    sortOrder: 'asc'
};

// ============================================================================
// Utility Functions
// ============================================================================

function showNotification(message, type = 'info') {
    const notification = document.getElementById('notification');
    if (!notification) return;

    notification.textContent = message;
    notification.className = `notification ${type} show`;

    setTimeout(() => {
        notification.classList.remove('show');
    }, 5000);
}

function showLoading(show = true) {
    const loading = document.getElementById('loading');
    if (loading) {
        loading.style.display = show ? 'flex' : 'none';
    }
}

function formatDateTime(isoString) {
    const date = new Date(isoString);
    return date.toLocaleString('en-US', {
        weekday: 'short',
        month: 'short',
        day: 'numeric',
        hour: 'numeric',
        minute: '2-digit'
    });
}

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

// ============================================================================
// API Communication
// ============================================================================

async function apiRequest(url, options = {}) {
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json'
        }
    };

    const response = await fetch(url, { ...defaultOptions, ...options });
    const data = await response.json();

    if (!data.success) {
        throw new Error(data.error || 'An error occurred');
    }

    return data.data;
}

// ============================================================================
// Task Management
// ============================================================================

async function loadTasks(page = 1) {
    showLoading(true);
    try {
        const params = new URLSearchParams({
            page: page,
            per_page: 20,
            sort_by: appState.sortBy,
            order: appState.sortOrder
        });

        if (appState.searchTerm) {
            params.append('search', appState.searchTerm);
        }
        if (appState.filters.priority) {
            params.append('filter_priority', appState.filters.priority);
        }
        if (appState.filters.category) {
            params.append('filter_category', appState.filters.category);
        }
        if (appState.filters.completed !== null) {
            params.append('filter_completed', appState.filters.completed);
        }

        const data = await apiRequest(`/api/tasks?${params}`);
        appState.tasks = data.tasks;
        appState.currentPage = data.current_page;
        appState.totalPages = data.pages;

        displayTasks(data.tasks);
        updatePagination(data);
    } catch (error) {
        showNotification(`Error loading tasks: ${error.message}`, 'error');
    } finally {
        showLoading(false);
    }
}

async function deleteTask(taskId) {
    if (!confirm('Are you sure you want to delete this task?')) return;

    try {
        const data = await apiRequest(`/api/tasks/${taskId}`, { method: 'DELETE' });

        showNotification(`${data.message}`, 'success');

        // Show undo button
        showUndoNotification(data.undo_id, data.deleted_id);

        // Reload tasks
        loadTasks(appState.currentPage);
    } catch (error) {
        showNotification(`Error deleting task: ${error.message}`, 'error');
    }
}

async function undoDelete(undoId) {
    try {
        await apiRequest(`/api/tasks/${undoId}/undo`, { method: 'POST' });
        showNotification('Task restored successfully!', 'success');
        loadTasks(appState.currentPage);
    } catch (error) {
        showNotification(`Error undoing delete: ${error.message}`, 'error');
    }
}

async function editTask(taskId) {
    const task = appState.tasks.find(t => t.id === taskId);
    if (!task) return;

    const newTitle = prompt('Edit task title:', task.title);
    if (!newTitle || newTitle === task.title) return;

    try {
        await apiRequest(`/api/tasks/${taskId}`, {
            method: 'PUT',
            body: JSON.stringify({ title: newTitle })
        });

        showNotification('Task updated successfully!', 'success');
        loadTasks(appState.currentPage);
    } catch (error) {
        showNotification(`Error updating task: ${error.message}`, 'error');
    }
}

async function toggleComplete(taskId, completed) {
    try {
        await apiRequest(`/api/tasks/${taskId}`, {
            method: 'PUT',
            body: JSON.stringify({ completed: !completed })
        });

        loadTasks(appState.currentPage);
    } catch (error) {
        showNotification(`Error updating task: ${error.message}`, 'error');
    }
}

// ============================================================================
// Display Functions
// ============================================================================

function displayTasks(tasks) {
    const container = document.getElementById('tasksContainer') || document.getElementById('tasksPreview');
    if (!container) return;

    if (tasks.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <i class="fas fa-inbox"></i>
                <p>No tasks found.</p>
            </div>
        `;
        return;
    }

    let html = '<div class="task-list-detailed">';

    tasks.forEach(task => {
        const priorityColor = {
            'high': '#ef4444',
            'medium': '#f59e0b',
            'low': '#10b981'
        }[task.priority] || '#3b82f6';

        const categoryIcon = {
            'work': 'briefcase',
            'personal': 'user',
            'health': 'heartbeat',
            'social': 'users',
            'learning': 'book'
        }[task.category] || 'tag';

        const completedClass = task.completed ? 'style="opacity: 0.6; text-decoration: line-through;"' : '';

        html += `
            <div class="task-card" ${completedClass}>
                <div class="task-card-header" style="border-left: 4px solid ${priorityColor}">
                    <div class="task-title">
                        <input type="checkbox" ${task.completed ? 'checked' : ''}
                               onchange="toggleComplete(${task.id}, ${task.completed})"
                               style="cursor: pointer;">
                        <h4><i class="fas fa-${categoryIcon}"></i> ${escapeHtml(task.title)}</h4>
                    </div>
                    <div class="task-badges">
                        <span class="badge badge-${task.priority}">${task.priority}</span>
                        <span class="badge badge-category">${task.category}</span>
                    </div>
                </div>
                <div class="task-card-body">
                    <div class="task-time">
                        <i class="fas fa-clock"></i>
                        ${formatDateTime(task.start_time)}
                    </div>
                    <div class="task-duration">
                        <i class="fas fa-hourglass-half"></i>
                        ${task.duration_minutes} minutes
                    </div>
                    ${task.description ? `<p class="task-description">${escapeHtml(task.description)}</p>` : ''}
                    ${task.recurrence ? `
                        <div class="task-recurrence">
                            <i class="fas fa-sync-alt"></i>
                            Recurring: ${task.recurrence.frequency}
                        </div>
                    ` : ''}
                </div>
                <div class="task-card-actions">
                    <button class="btn btn-sm btn-secondary" onclick="editTask(${task.id})">
                        <i class="fas fa-edit"></i> Edit
                    </button>
                    <button class="btn btn-sm btn-danger" onclick="deleteTask(${task.id})">
                        <i class="fas fa-trash"></i> Delete
                    </button>
                </div>
            </div>
        `;
    });

    html += '</div>';
    container.innerHTML = html;
}

function updatePagination(data) {
    const paginationContainer = document.getElementById('pagination');
    if (!paginationContainer) return;

    if (data.pages <= 1) {
        paginationContainer.innerHTML = '';
        return;
    }

    let html = '<div class="pagination">';

    // Previous button
    if (data.has_prev) {
        html += `<button class="btn btn-secondary" onclick="loadTasks(${data.current_page - 1})">
            <i class="fas fa-chevron-left"></i> Previous
        </button>`;
    }

    // Page info
    html += `<span class="page-info">Page ${data.current_page} of ${data.pages}</span>`;

    // Next button
    if (data.has_next) {
        html += `<button class="btn btn-secondary" onclick="loadTasks(${data.current_page + 1})">
            Next <i class="fas fa-chevron-right"></i>
        </button>`;
    }

    html += '</div>';
    paginationContainer.innerHTML = html;
}

function showUndoNotification(undoId, taskId) {
    const undoContainer = document.createElement('div');
    undoContainer.className = 'notification warning show';
    undoContainer.innerHTML = `
        Task deleted.
        <button class="btn btn-sm" onclick="undoDelete(${undoId}); this.parentElement.remove();" style="margin-left: 10px;">
            <i class="fas fa-undo"></i> Undo
        </button>
    `;
    document.body.appendChild(undoContainer);

    setTimeout(() => {
        undoContainer.remove();
    }, 10000);
}

// ============================================================================
// Search and Filter
// ============================================================================

const searchTasks = debounce((searchTerm) => {
    appState.searchTerm = searchTerm;
    loadTasks(1);
}, 300);

function filterByPriority(priority) {
    appState.filters.priority = priority === 'all' ? null : priority;
    loadTasks(1);
}

function filterByCategory(category) {
    appState.filters.category = category === 'all' ? null : category;
    loadTasks(1);
}

function sortTasks(sortBy) {
    if (appState.sortBy === sortBy) {
        appState.sortOrder = appState.sortOrder === 'asc' ? 'desc' : 'asc';
    } else {
        appState.sortBy = sortBy;
        appState.sortOrder = 'asc';
    }
    loadTasks(appState.currentPage);
}

// ============================================================================
// Keyboard Shortcuts
// ============================================================================

document.addEventListener('keydown', (e) => {
    // Ctrl+K or Cmd+K: Focus search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        const searchInput = document.getElementById('searchInput');
        if (searchInput) searchInput.focus();
    }

    // Escape: Clear search
    if (e.key === 'Escape') {
        const searchInput = document.getElementById('searchInput');
        if (searchInput && document.activeElement === searchInput) {
            searchInput.value = '';
            appState.searchTerm = '';
            loadTasks(1);
        }
    }

    // Ctrl+R or Cmd+R: Refresh tasks
    if ((e.ctrlKey || e.metaKey) && e.key === 'r') {
        e.preventDefault();
        loadTasks(appState.currentPage);
        showNotification('Tasks refreshed', 'info');
    }
});

// ============================================================================
// Utility Functions
// ============================================================================

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ============================================================================
// Error Handling
// ============================================================================

window.addEventListener('unhandledrejection', (event) => {
    console.error('Unhandled promise rejection:', event.reason);
    showNotification('An unexpected error occurred', 'error');
});

// ============================================================================
// Initialize
// ============================================================================

// Auto-load tasks on dashboard/task pages
if (document.getElementById('tasksContainer') || document.getElementById('tasksList')) {
    document.addEventListener('DOMContentLoaded', () => {
        loadTasks(1);
    });
}

// Export functions for use in other scripts
window.loadTasks = loadTasks;
window.deleteTask = deleteTask;
window.editTask = editTask;
window.undoDelete = undoDelete;
window.toggleComplete = toggleComplete;
window.searchTasks = searchTasks;
window.filterByPriority = filterByPriority;
window.filterByCategory = filterByCategory;
window.sortTasks = sortTasks;
