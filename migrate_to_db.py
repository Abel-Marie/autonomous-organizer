"""
Migration script: JSON to SQLite Database
Migrates tasks from tasks.json to the new SQLite database
"""

import json
from datetime import datetime
from pathlib import Path

from app import app, db
from models import Task
from config import Config

def migrate_json_to_db():
    """Migrate tasks from JSON file to database"""

    print("\n" + "="*70)
    print("  MIGRATION: JSON to SQLite Database")
    print("="*70 + "\n")

    tasks_file = Config.TASKS_FILE

    if not tasks_file.exists():
        print(f"[OK] No existing tasks file found at {tasks_file}")
        print("  Starting with fresh database.")
        return

    try:
        # Load existing tasks
        with open(tasks_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            json_tasks = data.get('tasks', [])

        if not json_tasks:
            print("[OK] No tasks found in JSON file.")
            return

        print(f"Found {len(json_tasks)} tasks in JSON file")
        print("Migrating to database...\n")

        migrated = 0
        skipped = 0

        for task_data in json_tasks:
            try:
                # Create task
                task = Task(
                    title=task_data.get('title', 'Untitled'),
                    description=task_data.get('description'),
                    priority=task_data.get('priority', 'medium'),
                    category=task_data.get('category', 'other'),
                    start_time=datetime.fromisoformat(task_data['start_time']),
                    duration_minutes=task_data.get('duration_minutes', 60)
                )

                # Handle recurrence if present
                if 'recurrence' in task_data and task_data['recurrence']:
                    rec = task_data['recurrence']
                    task.is_recurring = True
                    task.recurrence_frequency = rec.get('frequency')
                    task.recurrence_interval = rec.get('interval', 1)
                    task.recurrence_count = rec.get('count')
                    if rec.get('until'):
                        try:
                            task.recurrence_until = datetime.fromisoformat(rec['until'])
                        except:
                            pass
                    if rec.get('days'):
                        if isinstance(rec['days'], list):
                            task.recurrence_days = ','.join(rec['days'])
                        else:
                            task.recurrence_days = rec['days']

                db.session.add(task)
                migrated += 1
                print(f"  [OK] Migrated: {task.title}")

            except Exception as e:
                print(f"  [ERROR] Skipped task due to error: {e}")
                skipped += 1
                continue

        # Commit all tasks
        db.session.commit()

        print(f"\n" + "="*70)
        print(f"Migration Complete!")
        print(f"  • Migrated: {migrated} tasks")
        print(f"  • Skipped:  {skipped} tasks")
        print("="*70)

        # Backup original file
        backup_file = tasks_file.parent / f"{tasks_file.stem}_backup.json"
        import shutil
        shutil.copy2(tasks_file, backup_file)
        print(f"\n[OK] Original file backed up to: {backup_file}")

    except Exception as e:
        print(f"\n[ERROR] Migration failed: {e}")
        db.session.rollback()
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    with app.app_context():
        # Create tables
        db.create_all()
        print("[OK] Database tables created")

        # Run migration
        migrate_json_to_db()

        print("\n*** Database is ready to use!")
        print("   You can now start the application with: python app.py\n")
