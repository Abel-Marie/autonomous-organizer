"""
Flask web application for Autonomous Personal Organizer - IMPROVED VERSION
Provides a web interface for managing tasks and calendar integration.

Improvements:
- Security: Rate limiting, input validation, proper error handling
- Performance: Caching, database instead of JSON, async processing
- UX: Pagination, search, undo functionality
- Code Quality: Logging, structured responses, better organization
"""

from flask import Flask, render_template, request, jsonify, g
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_caching import Cache
from flask_cors import CORS
from datetime import datetime, timedelta, timezone
from marshmallow import ValidationError
import logging
from logging.handlers import RotatingFileHandler
import uuid
import traceback

from config import Config
from models import db, Task, APIUsage, DeletedTask
from schemas import TaskSchema, ProcessTasksSchema, ExportSchema, PaginationSchema
from organizer import process_text_input
from google_calendar import GoogleCalendarClient, export_tasks_to_calendar

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
cache = Cache(app)
CORS(app)  # Enable CORS for API endpoints

# Rate limiting
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=[Config.RATELIMIT_DEFAULT],
    storage_uri=Config.RATELIMIT_STORAGE_URL
)

# Setup logging
def setup_logging():
    """Configure application logging"""
    if not app.debug:
        file_handler = RotatingFileHandler(
            Config.LOG_FILE,
            maxBytes=Config.LOG_MAX_BYTES,
            backupCount=Config.LOG_BACKUP_COUNT
        )
        file_handler.setFormatter(logging.Formatter(
            '[%(asctime)s] %(levelname)s in %(module)s: %(message)s'
        ))
        file_handler.setLevel(getattr(logging, Config.LOG_LEVEL))
        app.logger.addHandler(file_handler)
        app.logger.setLevel(getattr(logging, Config.LOG_LEVEL))
        app.logger.info('Autonomous Personal Organizer startup')

setup_logging()

# Initialize database
with app.app_context():
    db.create_all()
    app.logger.info('Database initialized')


# ============================================================================
# Utility Functions
# ============================================================================

def api_response(data=None, error=None, status=200, request_id=None):
    """Standardized API response format"""
    response = {
        'success': error is None,
        'timestamp': datetime.now(timezone.utc).isoformat(),
        'request_id': request_id or str(uuid.uuid4())
    }
    if data is not None:
        response['data'] = data
    if error:
        response['error'] = error
    return jsonify(response), status


def log_api_usage(service, success=True, response_time_ms=0, error=None, tokens=0):
    """Log API usage for monitoring"""
    try:
        usage = APIUsage(
            endpoint=request.endpoint,
            service=service,
            tokens_used=tokens,
            response_time_ms=response_time_ms,
            success=success,
            error_message=error
        )
        db.session.add(usage)
        db.session.commit()
    except Exception as e:
        app.logger.error(f'Failed to log API usage: {e}')


@app.before_request
def before_request():
    """Store request start time"""
    g.request_start_time = datetime.now(timezone.utc)
    g.request_id = str(uuid.uuid4())


@app.after_request
def after_request(response):
    """Log request completion"""
    if hasattr(g, 'request_start_time'):
        elapsed = (datetime.now(timezone.utc) - g.request_start_time).total_seconds() * 1000
        app.logger.info(f'{request.method} {request.path} - {response.status_code} - {elapsed:.2f}ms')
    return response


# ============================================================================
# Error Handlers
# ============================================================================

@app.errorhandler(ValidationError)
def handle_validation_error(e):
    """Handle marshmallow validation errors"""
    app.logger.warning(f'Validation error: {e.messages}')
    return api_response(error={'validation_errors': e.messages}, status=400)


@app.errorhandler(429)
def ratelimit_handler(e):
    """Handle rate limit exceeded"""
    app.logger.warning(f'Rate limit exceeded for {request.remote_addr}')
    return api_response(
        error='Rate limit exceeded. Please try again later.',
        status=429
    )


@app.errorhandler(500)
def internal_error(e):
    """Handle internal server errors"""
    app.logger.error(f'Internal error: {str(e)}\n{traceback.format_exc()}')
    db.session.rollback()  # Rollback any pending transactions
    return api_response(
        error='An internal server error occurred. Please try again later.',
        status=500
    )


@app.errorhandler(404)
def not_found_error(e):
    """Handle 404 errors"""
    return api_response(error='Resource not found', status=404)


# ============================================================================
# Routes - Pages
# ============================================================================

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')


@app.route('/dashboard')
def dashboard():
    """Dashboard page"""
    return render_template('dashboard.html')


@app.route('/calendar')
def calendar_view():
    """Calendar view page"""
    return render_template('calendar.html')


@app.route('/settings')
def settings():
    """Settings page"""
    return render_template('settings.html')


# ============================================================================
# API Routes - Task Management
# ============================================================================

@app.route('/api/tasks', methods=['GET'])
@cache.cached(timeout=60, query_string=True)
def get_tasks():
    """Get all tasks with pagination, filtering, and search"""
    try:
        # Validate query parameters
        schema = PaginationSchema()
        params = schema.load(request.args)

        # Build query
        query = Task.query

        # Apply filters
        if 'filter_priority' in params:
            query = query.filter(Task.priority == params['filter_priority'])
        if 'filter_category' in params:
            query = query.filter(Task.category == params['filter_category'])
        if 'filter_completed' in params:
            query = query.filter(Task.completed == params['filter_completed'])

        # Apply search
        if 'search' in params and params['search']:
            search_term = f"%{params['search']}%"
            query = query.filter(
                db.or_(
                    Task.title.ilike(search_term),
                    Task.description.ilike(search_term)
                )
            )

        # Apply sorting
        sort_field = getattr(Task, params.get('sort_by', 'start_time'))
        if params.get('order') == 'desc':
            query = query.order_by(sort_field.desc())
        else:
            query = query.order_by(sort_field.asc())

        # Paginate
        page = params.get('page', 1)
        per_page = params.get('per_page', 20)
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return api_response(data={
            'tasks': [task.to_dict() for task in pagination.items],
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page,
            'per_page': per_page,
            'has_next': pagination.has_next,
            'has_prev': pagination.has_prev
        })

    except ValidationError as e:
        raise
    except Exception as e:
        app.logger.error(f'Error getting tasks: {e}')
        return api_response(error=str(e), status=500)


@app.route('/api/tasks', methods=['POST'])
@limiter.limit("30 per minute")
def add_task():
    """Add a single task manually"""
    try:
        # Validate input
        schema = TaskSchema()
        task_data = schema.load(request.json)

        # Create task
        task = Task(
            title=task_data['title'],
            description=task_data.get('description'),
            priority=task_data['priority'],
            category=task_data['category'],
            start_time=task_data['start_time'],
            duration_minutes=task_data.get('duration_minutes', 60)
        )

        # Handle recurrence
        if 'recurrence' in task_data and task_data['recurrence']:
            rec = task_data['recurrence']
            task.is_recurring = True
            task.recurrence_frequency = rec.get('frequency')
            task.recurrence_interval = rec.get('interval', 1)
            task.recurrence_count = rec.get('count')
            if rec.get('until'):
                task.recurrence_until = datetime.fromisoformat(rec['until'])
            if rec.get('days'):
                task.recurrence_days = ','.join(rec['days'])

        db.session.add(task)
        db.session.commit()

        # Clear cache
        cache.delete_memoized(get_tasks)

        app.logger.info(f'Created task: {task.title}')
        return api_response(data={'task': task.to_dict()}, status=201)

    except ValidationError as e:
        raise
    except Exception as e:
        app.logger.error(f'Error adding task: {e}')
        db.session.rollback()
        return api_response(error=str(e), status=500)


@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
@limiter.limit("30 per minute")
def update_task(task_id):
    """Update an existing task"""
    try:
        task = Task.query.get_or_404(task_id)

        # Validate input
        schema = TaskSchema(partial=True)
        task_data = schema.load(request.json)

        # Update fields
        for key, value in task_data.items():
            if key not in ['id', 'created_at', 'completed_at'] and hasattr(task, key):
                setattr(task, key, value)

        task.updated_at = datetime.utcnow()
        db.session.commit()

        # Clear cache
        cache.delete_memoized(get_tasks)

        app.logger.info(f'Updated task {task_id}: {task.title}')
        return api_response(data={'task': task.to_dict()})

    except ValidationError as e:
        raise
    except Exception as e:
        app.logger.error(f'Error updating task {task_id}: {e}')
        db.session.rollback()
        return api_response(error=str(e), status=500)


@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
@limiter.limit("30 per minute")
def delete_task(task_id):
    """Delete a task (soft delete with undo capability)"""
    try:
        task = Task.query.get_or_404(task_id)

        # Store for undo functionality
        deleted_task = DeletedTask(task_data=task.to_dict())
        db.session.add(deleted_task)

        # Delete task
        db.session.delete(task)
        db.session.commit()

        # Clear cache
        cache.delete_memoized(get_tasks)

        app.logger.info(f'Deleted task {task_id}: {task.title}')
        return api_response(data={
            'deleted_id': task_id,
            'undo_id': deleted_task.id,
            'message': 'Task deleted. You can undo this action within 7 days.'
        })

    except Exception as e:
        app.logger.error(f'Error deleting task {task_id}: {e}')
        db.session.rollback()
        return api_response(error=str(e), status=500)


@app.route('/api/tasks/<int:task_id>/undo', methods=['POST'])
@limiter.limit("10 per minute")
def undo_delete_task(task_id):
    """Undo a task deletion"""
    try:
        deleted_task = DeletedTask.query.get_or_404(task_id)

        if deleted_task.is_expired():
            return api_response(error='Undo period expired (7 days)', status=400)

        # Recreate task
        task_data = deleted_task.task_data
        task = Task(
            title=task_data['title'],
            description=task_data.get('description'),
            priority=task_data['priority'],
            category=task_data['category'],
            start_time=datetime.fromisoformat(task_data['start_time']),
            duration_minutes=task_data['duration_minutes']
        )

        db.session.add(task)
        db.session.delete(deleted_task)
        db.session.commit()

        # Clear cache
        cache.delete_memoized(get_tasks)

        app.logger.info(f'Undid deletion of task: {task.title}')
        return api_response(data={'task': task.to_dict()})

    except Exception as e:
        app.logger.error(f'Error undoing delete {task_id}: {e}')
        db.session.rollback()
        return api_response(error=str(e), status=500)


@app.route('/api/tasks/clear', methods=['POST'])
@limiter.limit("5 per hour")
def clear_tasks():
    """Clear all tasks"""
    try:
        count = Task.query.delete()
        db.session.commit()

        # Clear cache
        cache.delete_memoized(get_tasks)

        app.logger.warning(f'Cleared all tasks ({count} tasks deleted)')
        return api_response(data={'deleted_count': count})

    except Exception as e:
        app.logger.error(f'Error clearing tasks: {e}')
        db.session.rollback()
        return api_response(error=str(e), status=500)


# ============================================================================
# API Routes - AI Processing
# ============================================================================

@app.route('/api/process', methods=['POST'])
@limiter.limit(Config.RATELIMIT_API_PROCESS)
def process_tasks():
    """Process natural language input into structured tasks"""
    start_time = datetime.now(timezone.utc)

    try:
        # Validate input
        schema = ProcessTasksSchema()
        data = schema.load(request.json)

        # Process tasks
        tasks_data = process_text_input(data['text'], use_mock=data['use_mock'])

        # Save tasks to database
        tasks = []
        for task_data in tasks_data:
            task = Task(
                title=task_data['title'],
                description=task_data.get('description'),
                priority=task_data['priority'],
                category=task_data['category'],
                start_time=datetime.fromisoformat(task_data['start_time']),
                duration_minutes=task_data.get('duration_minutes', 60)
            )

            # Handle recurrence
            if 'recurrence' in task_data:
                rec = task_data['recurrence']
                task.is_recurring = True
                task.recurrence_frequency = rec.get('frequency')

            tasks.append(task)

        db.session.add_all(tasks)
        db.session.commit()

        # Clear cache
        cache.delete_memoized(get_tasks)

        # Log API usage
        elapsed_ms = int((datetime.now(timezone.utc) - start_time).total_seconds() * 1000)
        log_api_usage('gemini', success=True, response_time_ms=elapsed_ms)

        app.logger.info(f'Processed {len(tasks)} tasks from text input')
        return api_response(data={
            'tasks': [task.to_dict() for task in tasks],
            'count': len(tasks)
        })

    except ValidationError as e:
        raise
    except Exception as e:
        # Log failure
        elapsed_ms = int((datetime.now(timezone.utc) - start_time).total_seconds() * 1000)
        log_api_usage('gemini', success=False, response_time_ms=elapsed_ms, error=str(e))

        app.logger.error(f'Error processing tasks: {e}')
        db.session.rollback()
        return api_response(error=str(e), status=500)


# ============================================================================
# API Routes - Calendar Integration
# ============================================================================

@app.route('/api/export', methods=['POST'])
@limiter.limit("10 per hour")
def export_to_calendar():
    """Export tasks to Google Calendar"""
    try:
        schema = ExportSchema()
        data = schema.load(request.json or {})

        # Get tasks
        tasks = Task.query.filter_by(completed=False).all()

        if not tasks:
            return api_response(error='No tasks to export', status=400)

        tasks_data = [task.to_dict() for task in tasks]

        if data['use_mock']:
            return api_response(data={
                'message': f'Mock export: {len(tasks)} tasks would be created',
                'tasks': tasks_data
            })

        # Real export - check for credentials first
        if not Config.GOOGLE_CREDENTIALS_FILE.exists():
            return api_response(
                error=f'Google Calendar credentials not found. Please download credentials.json from Google Cloud Console and save it in the project directory. See SETUP_CALENDAR.md for instructions.',
                status=400
            )

        success = export_tasks_to_calendar(tasks_data, data.get('calendar_id', 'primary'))

        if success:
            # Update tasks with calendar sync status
            for task in tasks:
                task.updated_at = datetime.now(timezone.utc)
            db.session.commit()

            log_api_usage('google_calendar', success=True)
            return api_response(data={
                'message': f'Successfully exported {len(tasks)} tasks to Google Calendar'
            })
        else:
            log_api_usage('google_calendar', success=False)
            return api_response(error='Google Calendar export failed. Please check your credentials and ensure the Calendar API is enabled.', status=500)

    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        app.logger.error(f'Error exporting to calendar: {e}\n{error_details}')
        log_api_usage('google_calendar', success=False, error=str(e))
        return api_response(error=f'Export error: {str(e)}', status=500)


@app.route('/api/conflicts', methods=['POST'])
@limiter.limit("20 per hour")
def check_conflicts():
    """Check for scheduling conflicts"""
    try:
        tasks = Task.query.filter_by(completed=False).all()

        if not tasks:
            return api_response(error='No tasks to check', status=400)

        client = GoogleCalendarClient()

        if not client.authenticate():
            return api_response(error='Failed to authenticate with Google Calendar', status=500)

        conflicts_data = []
        for task in tasks:
            conflicts = client.check_conflicts(task.to_dict())
            if conflicts:
                conflicts_data.append({
                    'task_id': task.id,
                    'task_title': task.title,
                    'task_time': task.start_time.isoformat(),
                    'conflicts': conflicts
                })

        return api_response(data={
            'has_conflicts': len(conflicts_data) > 0,
            'conflicts': conflicts_data
        })

    except Exception as e:
        app.logger.error(f'Error checking conflicts: {e}')
        return api_response(error=str(e), status=500)


@app.route('/api/calendar/events', methods=['GET'])
@cache.cached(timeout=300)
def get_calendar_events():
    """Get upcoming calendar events"""
    try:
        max_results = request.args.get('max_results', 10, type=int)
        client = GoogleCalendarClient()

        if not client.authenticate():
            return api_response(error='Failed to authenticate with Google Calendar', status=500)

        events = client.get_upcoming_events(max_results=max_results)

        return api_response(data={
            'events': events,
            'count': len(events)
        })

    except Exception as e:
        app.logger.error(f'Error getting calendar events: {e}')
        return api_response(error=str(e), status=500)


# ============================================================================
# API Routes - Configuration & Stats
# ============================================================================

@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration status (sanitized)"""
    return api_response(data={
        'ai_configured': bool(Config.GEMINI_API_KEY),
        'ai_model': Config.GEMINI_MODEL,
        'calendar_configured': Config.GOOGLE_CREDENTIALS_FILE.exists(),
        'max_task_length': Config.MAX_TASK_INPUT_LENGTH,
        'max_tasks_per_request': Config.MAX_TASKS_PER_REQUEST
    })


@app.route('/api/stats', methods=['GET'])
@cache.cached(timeout=60)
def get_stats():
    """Get task statistics"""
    try:
        total_tasks = Task.query.count()
        completed_tasks = Task.query.filter_by(completed=True).count()
        high_priority = Task.query.filter_by(priority='high', completed=False).count()
        upcoming_today = Task.query.filter(
            Task.start_time >= datetime.now().replace(hour=0, minute=0, second=0),
            Task.start_time < datetime.now().replace(hour=23, minute=59, second=59),
            Task.completed == False
        ).count()

        # Category breakdown
        categories = db.session.query(
            Task.category,
            db.func.count(Task.id)
        ).filter_by(completed=False).group_by(Task.category).all()

        return api_response(data={
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'pending_tasks': total_tasks - completed_tasks,
            'high_priority_tasks': high_priority,
            'upcoming_today': upcoming_today,
            'categories': {cat: count for cat, count in categories}
        })

    except Exception as e:
        app.logger.error(f'Error getting stats: {e}')
        return api_response(error=str(e), status=500)


# ============================================================================
# Maintenance Routes
# ============================================================================

@app.route('/api/maintenance/cleanup', methods=['POST'])
@limiter.limit("1 per day")
def cleanup_old_data():
    """Clean up old deleted tasks"""
    try:
        # Delete tasks older than 7 days
        cutoff = datetime.utcnow() - timedelta(days=7)
        count = DeletedTask.query.filter(DeletedTask.deleted_at < cutoff).delete()
        db.session.commit()

        app.logger.info(f'Cleaned up {count} old deleted tasks')
        return api_response(data={'cleaned_count': count})

    except Exception as e:
        app.logger.error(f'Error during cleanup: {e}')
        db.session.rollback()
        return api_response(error=str(e), status=500)


# ============================================================================
# OAuth / Authentication Routes
# ============================================================================

@app.route('/api/auth/status', methods=['GET'])
def check_auth_status():
    """Check if Google Calendar OAuth is set up"""
    try:
        from pathlib import Path

        # Check if credentials.json exists and is valid
        creds_file = Path('credentials.json')
        token_file = Path('token.pickle')

        has_credentials = creds_file.exists()
        has_token = token_file.exists()

        # Check if credentials.json has placeholder values
        is_configured = False
        if has_credentials:
            try:
                import json
                with open(creds_file, 'r') as f:
                    creds_data = json.load(f)
                    # Check if it's not placeholder
                    client_id = creds_data.get('installed', {}).get('client_id', '')
                    is_configured = 'YOUR_CLIENT_ID' not in client_id
            except:
                is_configured = False

        return api_response(data={
            'has_credentials': has_credentials,
            'is_configured': is_configured,
            'has_token': has_token,
            'ready_to_export': is_configured and has_token
        })

    except Exception as e:
        app.logger.error(f'Error checking auth status: {e}')
        return api_response(error=str(e), status=500)


@app.route('/api/auth/setup', methods=['POST'])
def initiate_oauth_setup():
    """Initiate OAuth setup flow"""
    try:
        from pathlib import Path
        import json

        creds_file = Path('credentials.json')

        # Check if credentials.json exists
        if not creds_file.exists():
            return api_response(
                error='credentials.json not found. Please download OAuth credentials from Google Cloud Console.',
                status=400,
                data={
                    'setup_required': True,
                    'instructions_url': 'https://console.cloud.google.com/apis/credentials'
                }
            )

        # Check if it's configured
        with open(creds_file, 'r') as f:
            creds_data = json.load(f)
            client_id = creds_data.get('installed', {}).get('client_id', '')
            if 'YOUR_CLIENT_ID' in client_id:
                return api_response(
                    error='credentials.json contains placeholder values. Please download real OAuth credentials from Google Cloud Console.',
                    status=400,
                    data={
                        'setup_required': True,
                        'instructions_url': 'https://console.cloud.google.com/apis/credentials'
                    }
                )

        # Try to authenticate - this will open browser
        client = GoogleCalendarClient()
        success = client.authenticate()

        if success:
            return api_response(data={
                'message': 'Successfully authenticated with Google Calendar!',
                'authenticated': True
            })
        else:
            return api_response(
                error='Authentication failed. Please try again.',
                status=500
            )

    except Exception as e:
        import traceback
        error_details = traceback.format_exc()
        app.logger.error(f'Error during OAuth setup: {e}\n{error_details}')
        return api_response(error=f'OAuth setup error: {str(e)}', status=500)


@app.route('/auth/google')
def google_auth_start():
    """Start Google OAuth flow (web-based)"""
    try:
        from simple_google_auth import SimpleGoogleAuth

        auth = SimpleGoogleAuth()
        authorization_url, state = auth.get_authorization_url()

        if authorization_url:
            # Store state in session for verification
            from flask import session
            session['oauth_state'] = state

            # Redirect to Google's authorization page
            from flask import redirect
            return redirect(authorization_url)
        else:
            return "Error: Could not generate authorization URL. Please check credentials.json", 500

    except Exception as e:
        app.logger.error(f'Error starting OAuth: {e}')
        return f"Error: {str(e)}", 500


@app.route('/oauth2callback')
def oauth2callback():
    """Handle OAuth callback from Google"""
    try:
        from simple_google_auth import SimpleGoogleAuth
        from flask import request, redirect

        auth = SimpleGoogleAuth()

        # Get the authorization response
        authorization_response = request.url

        # Exchange code for token
        success = auth.exchange_code_for_token(authorization_response)

        if success:
            # Redirect to calendar page
            return redirect('/calendar?auth=success')
        else:
            return redirect('/calendar?auth=failed')

    except Exception as e:
        app.logger.error(f'Error in OAuth callback: {e}')
        return redirect(f'/calendar?auth=error&message={str(e)}')


# ============================================================================
# Application Entry Point
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*70)
    print("  AUTONOMOUS PERSONAL ORGANIZER - Enhanced Web Interface")
    print("="*70 + "\n")
    print("*** New Features:")
    print("  - Database storage (SQLite)")
    print("  - Rate limiting & security")
    print("  - Pagination & search")
    print("  - Undo delete functionality")
    print("  - API usage tracking")
    print("  - Comprehensive logging")
    print("\nStarting web server...")
    print("\nOpen your browser and visit:")
    print("  http://localhost:5000")
    print("\nPress Ctrl+C to stop the server")
    print("="*70 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5000)
