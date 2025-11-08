"""
Flask web application for Autonomous Personal Organizer
Provides a web interface for managing tasks and calendar integration.
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from datetime import datetime
import os
import secrets

from organizer import process_text_input, load_tasks, save_tasks
from google_calendar import GoogleCalendarClient, export_tasks_to_calendar
from config import config

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)  # For session management


@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')


@app.route('/api/process', methods=['POST'])
def process_tasks():
    """Process natural language input into structured tasks"""
    try:
        data = request.get_json()
        text = data.get('text', '')
        use_mock = data.get('use_mock', False)

        if not text:
            return jsonify({'error': 'No text provided'}), 400

        # Process tasks
        tasks = process_text_input(text, use_mock=use_mock)

        return jsonify({
            'success': True,
            'tasks': tasks,
            'count': len(tasks)
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    """Get all saved tasks"""
    try:
        tasks = load_tasks()
        return jsonify({
            'success': True,
            'tasks': tasks,
            'count': len(tasks)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/tasks', methods=['POST'])
def add_task():
    """Add a single task manually"""
    try:
        data = request.get_json()

        # Validate required fields
        required = ['title', 'start_time', 'priority', 'category']
        for field in required:
            if field not in data:
                return jsonify({'error': f'Missing field: {field}'}), 400

        # Load existing tasks
        tasks = load_tasks()

        # Add new task
        task = {
            'title': data['title'],
            'priority': data['priority'],
            'category': data['category'],
            'start_time': data['start_time'],
            'duration_minutes': int(data.get('duration_minutes', 60)),
            'description': data.get('description', '')
        }

        # Add recurrence if specified
        if data.get('recurrence'):
            task['recurrence'] = data['recurrence']

        tasks.append(task)
        save_tasks(tasks)

        return jsonify({
            'success': True,
            'task': task
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/tasks/delete', methods=['POST'])
def delete_task():
    """Delete a task by index"""
    try:
        data = request.get_json()
        index = data.get('index')

        if index is None:
            return jsonify({'error': 'No index provided'}), 400

        tasks = load_tasks()

        if 0 <= index < len(tasks):
            deleted = tasks.pop(index)
            save_tasks(tasks)
            return jsonify({
                'success': True,
                'deleted': deleted
            })
        else:
            return jsonify({'error': 'Invalid index'}), 400

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/tasks/clear', methods=['POST'])
def clear_tasks():
    """Clear all tasks"""
    try:
        save_tasks([])
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/export', methods=['POST'])
def export_to_calendar():
    """Export tasks to Google Calendar"""
    try:
        data = request.get_json()
        use_mock = data.get('use_mock', False)

        tasks = load_tasks()

        if not tasks:
            return jsonify({'error': 'No tasks to export'}), 400

        if use_mock:
            # Mock export
            return jsonify({
                'success': True,
                'message': f'Mock export: {len(tasks)} tasks would be created',
                'tasks': tasks
            })
        else:
            # Real export
            success = export_tasks_to_calendar(tasks)

            if success:
                return jsonify({
                    'success': True,
                    'message': f'Successfully exported {len(tasks)} tasks to Google Calendar'
                })
            else:
                return jsonify({
                    'success': False,
                    'message': 'Some tasks failed to export. Check console for details.'
                })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/conflicts', methods=['POST'])
def check_conflicts():
    """Check for scheduling conflicts"""
    try:
        tasks = load_tasks()

        if not tasks:
            return jsonify({'error': 'No tasks to check'}), 400

        # Initialize Google Calendar client
        client = GoogleCalendarClient()

        if not client.authenticate():
            return jsonify({'error': 'Failed to authenticate with Google Calendar'}), 500

        # Check conflicts for each task
        conflicts_data = []
        for i, task in enumerate(tasks):
            conflicts = client.check_conflicts(task)
            if conflicts:
                conflicts_data.append({
                    'task_index': i,
                    'task_title': task['title'],
                    'task_time': task['start_time'],
                    'conflicts': conflicts
                })

        return jsonify({
            'success': True,
            'has_conflicts': len(conflicts_data) > 0,
            'conflicts': conflicts_data
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/calendar/events', methods=['GET'])
def get_calendar_events():
    """Get upcoming calendar events"""
    try:
        max_results = request.args.get('max_results', 10, type=int)

        client = GoogleCalendarClient()

        if not client.authenticate():
            return jsonify({'error': 'Failed to authenticate with Google Calendar'}), 500

        events = client.get_upcoming_events(max_results=max_results)

        return jsonify({
            'success': True,
            'events': events,
            'count': len(events)
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration status"""
    return jsonify({
        'gemini_configured': bool(config.GEMINI_API_KEY),
        'gemini_model': config.GEMINI_MODEL,
        'google_credentials_exist': config.GOOGLE_CREDENTIALS_FILE.exists()
    })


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


if __name__ == '__main__':
    print("\n" + "="*70)
    print("  AUTONOMOUS PERSONAL ORGANIZER - Web Interface")
    print("="*70 + "\n")
    print("Starting web server...")
    print("\nOpen your browser and visit:")
    print("  http://localhost:5000")
    print("\nPress Ctrl+C to stop the server")
    print("="*70 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5000)
