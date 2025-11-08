# Web Application Guide

Beautiful web interface for the Autonomous Personal Organizer with a modern, professional UI.

## Quick Start

### 1. Install Flask

```bash
pip install -r requirements.txt
```

This will install Flask along with all other dependencies.

### 2. Run the Web Server

```bash
python app.py
```

### 3. Open in Browser

Navigate to: **http://localhost:5000**

That's it! The web interface is now running.

## Features

The web interface provides:

### 🏠 Home Page
- **Natural language input** - Describe your tasks in plain English
- **AI-powered processing** - Instantly parse tasks with OpenAI
- **Visual task preview** - See structured tasks before exporting
- **Mock mode toggle** - Test without API calls
- **One-click export** - Send tasks to Google Calendar
- **Conflict checking** - Detect scheduling conflicts

### 📋 Tasks Dashboard
- **View all saved tasks** - See your task library
- **Statistics** - Total tasks, priorities, recurring events
- **Task management** - Delete individual tasks or clear all
- **Visual indicators** - Color-coded by priority
- **Category icons** - Easy task identification

### 📅 Calendar Page
- **Export to calendar** - One-click Google Calendar sync
- **Conflict detection** - Check for overlapping events
- **Upcoming events** - View next events from your calendar
- **Mock preview** - See what would be created

### ⚙️ Settings
- **System status** - Check API configuration
- **Quick links** - Direct access to OpenAI, Google Cloud, Calendar
- **Documentation** - Access all guides
- **Color reference** - See priority color coding

## Pages Overview

### Home (`/`)
Main page with task input and processing.

**Features:**
- Large textarea for natural language input
- Process with AI button
- Mock mode checkbox
- Task preview panel
- Export and conflict check buttons

### Dashboard (`/dashboard`)
Task management and statistics.

**Features:**
- Complete task list with details
- Task statistics cards
- Delete tasks
- Clear all tasks

### Calendar (`/calendar`)
Calendar integration features.

**Features:**
- Export tasks to Google Calendar
- Check for conflicts
- View upcoming events
- Adjust number of events to display

### Settings (`/settings`)
Configuration and system information.

**Features:**
- API configuration status
- Quick access links
- Documentation references
- Color coding reference

## API Endpoints

The web app uses these backend endpoints:

### Task Processing
- `POST /api/process` - Process natural language into tasks
- `GET /api/tasks` - Get all saved tasks
- `POST /api/tasks` - Add a single task
- `POST /api/tasks/delete` - Delete a task
- `POST /api/tasks/clear` - Clear all tasks

### Calendar Operations
- `POST /api/export` - Export tasks to Google Calendar
- `POST /api/conflicts` - Check for scheduling conflicts
- `GET /api/calendar/events` - Get upcoming events

### Configuration
- `GET /api/config` - Get system configuration status

## User Interface Design

### Color Scheme
- **Primary**: Indigo gradient (#6366f1 to #764ba2)
- **Success**: Green (#10b981)
- **Warning**: Amber (#f59e0b)
- **Danger**: Red (#ef4444)
- **Info**: Blue (#3b82f6)

### Priority Colors
Tasks are color-coded by priority:
- 🔴 **High**: Red (#ef4444)
- 🟡 **Medium**: Yellow (#f59e0b)
- 🟢 **Low**: Green (#10b981)
- 🔵 **Default**: Blue (#3b82f6)

### Responsive Design
The interface adapts to all screen sizes:
- **Desktop**: Full sidebar + main content
- **Tablet**: Optimized grid layouts
- **Mobile**: Stacked vertical layout

## Usage Examples

### Example 1: Quick Task Entry

1. Go to **Home** page
2. Type in the text area:
   ```
   This week:
   - Team meeting Monday 10am (high priority)
   - Gym Tuesday 6pm
   - Doctor appointment Wednesday 2pm
   ```
3. Click "Process with AI"
4. Review the parsed tasks
5. Click "Export to Calendar"

### Example 2: Check Conflicts Before Export

1. Process your tasks
2. Click "Check Conflicts"
3. Review any overlapping events
4. Adjust times if needed
5. Export to calendar

### Example 3: View and Manage Tasks

1. Go to **Dashboard**
2. See all saved tasks with statistics
3. Delete individual tasks as needed
4. Use "Clear All" to start fresh

### Example 4: View Calendar Events

1. Go to **Calendar** page
2. Set number of events (default: 10)
3. Click "Refresh"
4. View your upcoming calendar events

## Mock Mode

Test the system without making API calls:

**When to use:**
- Testing the interface
- No internet connection
- Saving API credits
- Demonstrating features

**How to use:**
1. Check the "Use Mock Mode" checkbox
2. Enter your tasks
3. Click "Process with AI"
4. See sample structured tasks
5. Click "Export to Calendar"
6. See mock export (no real events created)

## Configuration

### Environment Variables

The web app reads from your `.env` file:

```env
OPENAI_API_KEY=your-key-here
OPENAI_MODEL=gpt-4o-mini
GOOGLE_CREDENTIALS_FILE=credentials.json
```

### Port Configuration

Default port: **5000**

To change the port, edit `app.py`:

```python
app.run(debug=True, host='0.0.0.0', port=8080)  # Use port 8080
```

### Debug Mode

Debug mode is **enabled** by default for development.

To disable (for production):

```python
app.run(debug=False, host='0.0.0.0', port=5000)
```

## Keyboard Shortcuts

- **Ctrl+Enter** in text area: Submit form (process tasks)
- **Escape**: Close modals/notifications (if any)

## Browser Compatibility

Tested and works on:
- ✅ Chrome/Edge (recommended)
- ✅ Firefox
- ✅ Safari
- ✅ Opera

Minimum browser versions:
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## Performance

**Load Times:**
- Initial page load: < 1 second
- Task processing (with API): 2-5 seconds
- Task processing (mock): Instant
- Calendar export: 1-2 seconds per task

**Optimization:**
- CSS/JS loaded from CDN for faster delivery
- Asynchronous API calls
- Loading indicators for better UX
- Responsive animations

## Troubleshooting

### Web server won't start

**Error**: `Address already in use`

**Solution**: Port 5000 is already in use
```bash
# Find process using port 5000
netstat -ano | findstr :5000

# Kill the process or change port in app.py
```

### Tasks not processing

**Error**: "OPENAI_API_KEY not found"

**Solution**: Check your `.env` file
```bash
# Make sure .env exists and has:
OPENAI_API_KEY=sk-your-key-here
```

### Can't export to calendar

**Error**: "Failed to authenticate"

**Solution**: Download `credentials.json`
1. Go to Google Cloud Console
2. Download OAuth credentials
3. Save as `credentials.json` in project folder

### Page looks broken

**Issue**: CSS not loading

**Solution**: Clear browser cache
```
Ctrl + Shift + R  (Force refresh)
```

### Slow performance

**Issue**: Large number of tasks

**Solution**: Clear old tasks
1. Go to Dashboard
2. Click "Clear All"
3. Or delete individual old tasks

## Security

### Production Deployment

For production deployment:

1. **Disable Debug Mode**
   ```python
   app.run(debug=False)
   ```

2. **Use HTTPS**
   - Use a reverse proxy (nginx, Apache)
   - Configure SSL certificates

3. **Set Secret Key**
   ```python
   app.secret_key = os.getenv('SECRET_KEY')  # From .env
   ```

4. **Rate Limiting**
   - Add Flask-Limiter for API rate limiting

5. **Authentication**
   - Add user authentication if needed
   - Use Flask-Login or similar

### CORS

If accessing from different domain:

```bash
pip install flask-cors
```

```python
from flask_cors import CORS
CORS(app)
```

## Advanced Features

### Custom Styling

Edit `static/css/style.css` to customize:
- Colors (CSS variables at top)
- Fonts
- Spacing
- Animations

### Add New Pages

1. Create template in `templates/`
2. Add route in `app.py`
3. Add to sidebar navigation

Example:
```python
@app.route('/analytics')
def analytics():
    return render_template('analytics.html')
```

### Custom API Endpoints

Add endpoints in `app.py`:

```python
@app.route('/api/custom', methods=['POST'])
def custom_endpoint():
    # Your logic here
    return jsonify({'success': True})
```

## Deployment Options

### Local Network Access

Access from other devices on your network:

```python
app.run(debug=True, host='0.0.0.0', port=5000)
```

Then visit: `http://YOUR_IP:5000`

### Cloud Deployment

**Heroku:**
1. Create `Procfile`:
   ```
   web: python app.py
   ```
2. Deploy with Heroku CLI

**Docker:**
1. Create `Dockerfile`
2. Build and run container

**Vercel/Netlify:**
- Use serverless functions
- Adapt Flask routes

## Support

### Getting Help

1. Check `README.md` for general information
2. See `TROUBLESHOOTING` section above
3. Review Flask documentation: https://flask.palletsprojects.com/

### Reporting Issues

If you find bugs:
1. Check existing issues
2. Note error messages
3. Include steps to reproduce
4. Share screenshot if helpful

## Updates and Maintenance

### Updating Dependencies

```bash
pip install --upgrade -r requirements.txt
```

### Clearing Cache

```bash
# Clear Flask cache
rm -rf __pycache__
rm -rf templates/__pycache__

# Clear browser cache
Ctrl + Shift + Delete
```

## Tips and Best Practices

1. **Use mock mode for testing** - Save API credits
2. **Check conflicts before export** - Avoid double-booking
3. **Clear old tasks regularly** - Keep dashboard clean
4. **Export frequently** - Don't lose tasks
5. **Review parsed tasks** - Verify AI interpretation

---

**Enjoy your beautiful web interface!** 🎨✨

For more information, see:
- `README.md` - Complete documentation
- `QUICKSTART.md` - Quick setup guide
- `FEATURES.md` - Feature reference
