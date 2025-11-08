# 🚀 Quick Start - Web Interface

Get your web interface running in 3 simple steps!

## Step 1: Install Dependencies (30 seconds)

```bash
pip install -r requirements.txt
```

This installs Flask and all other dependencies.

## Step 2: Start the Web Server (5 seconds)

```bash
python app.py
```

You should see:

```
======================================================================
  AUTONOMOUS PERSONAL ORGANIZER - Web Interface
======================================================================

Starting web server...

Open your browser and visit:
  http://localhost:5000

Press Ctrl+C to stop the server
======================================================================

 * Running on http://0.0.0.0:5000
```

## Step 3: Open in Browser

Open your web browser and go to:

**http://localhost:5000**

🎉 **That's it! You're ready to use the web interface!**

## First Time Using?

### Try It Out (No Setup Required)

1. On the home page, check the **"Use Mock Mode"** checkbox
2. Type some tasks in the text area:
   ```
   This week:
   - Team meeting Monday 10am
   - Gym session Tuesday 6pm
   - Dentist Wednesday 2pm
   ```
3. Click **"Process with AI"**
4. See your tasks parsed and organized!

**Mock mode** lets you test without:
- OpenAI API setup
- Google Calendar setup
- Any API credits

### For Full Features (5-10 minutes setup)

1. **Get OpenAI API Key** (see QUICKSTART.md)
2. **Set up Google Calendar** (see GOOGLE_SETUP.md)
3. Uncheck "Use Mock Mode"
4. Process tasks with real AI
5. Export to your Google Calendar!

## What You Can Do

### 🏠 Home Page
- Type tasks in natural language
- Process with AI (or mock mode)
- Preview structured tasks
- Export to calendar
- Check for conflicts

### 📋 Dashboard
- View all your saved tasks
- See statistics (total, high priority, recurring)
- Delete tasks
- Manage your task library

### 📅 Calendar
- Export tasks to Google Calendar
- Check for scheduling conflicts
- View upcoming calendar events

### ⚙️ Settings
- Check system status
- Access documentation
- Quick links to APIs

## Tips

### Mock Mode vs Real Mode

**Use Mock Mode when:**
- Testing the interface
- Don't have API keys yet
- Want to demo features
- Saving API credits

**Use Real Mode when:**
- Ready to use OpenAI for parsing
- Want to export to Google Calendar
- Working with actual schedule

### Keyboard Shortcuts

- **Ctrl+Enter** in text area: Process tasks
- **F5**: Refresh page
- **Ctrl+R**: Reload page

## Common Questions

**Q: Do I need to set up APIs to try it?**
A: No! Use mock mode to try the interface without any setup.

**Q: How do I stop the server?**
A: Press `Ctrl+C` in the terminal where it's running.

**Q: Can I access it from my phone?**
A: Yes! Find your computer's IP and visit `http://YOUR_IP:5000`

**Q: Is my data saved?**
A: Yes, tasks are saved to `tasks.json` on your computer.

**Q: Can I use it offline?**
A: Yes in mock mode. Real mode needs internet for APIs.

## Next Steps

Once you're comfortable with the interface:

1. **Set up OpenAI** - See `QUICKSTART.md` step 2
2. **Set up Google Calendar** - See `QUICKSTART.md` step 4
3. **Start organizing!** - Use real mode with full features

## Need Help?

- **Web Interface Docs**: See `WEB_APP.md`
- **Setup Guide**: See `QUICKSTART.md`
- **Google Calendar**: See `GOOGLE_SETUP.md`
- **All Features**: See `FEATURES.md`

---

**Enjoy your beautiful web interface!** 🎨✨
