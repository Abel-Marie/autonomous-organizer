"""
Data validation schemas using Marshmallow
"""

from marshmallow import Schema, fields, validate, validates_schema, ValidationError
from datetime import datetime, timezone


class TaskSchema(Schema):
    """Schema for task validation"""

    id = fields.Int(dump_only=True)
    title = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=200),
        error_messages={'required': 'Task title is required'}
    )
    description = fields.Str(
        validate=validate.Length(max=2000),
        allow_none=True
    )
    priority = fields.Str(
        required=True,
        validate=validate.OneOf(['high', 'medium', 'low']),
        error_messages={'required': 'Priority is required'}
    )
    category = fields.Str(
        required=True,
        validate=validate.OneOf(['work', 'personal', 'health', 'social', 'learning', 'other']),
        error_messages={'required': 'Category is required'}
    )
    start_time = fields.DateTime(
        required=True,
        format='iso',
        error_messages={'required': 'Start time is required'}
    )
    duration_minutes = fields.Int(
        validate=validate.Range(min=1, max=1440),  # 1 minute to 24 hours
        load_default=60
    )
    completed = fields.Boolean(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)

    # Recurrence fields
    recurrence = fields.Dict(allow_none=True)

    @validates_schema
    def validate_task(self, data, **kwargs):
        """Validate task data"""
        if 'start_time' in data:
            from datetime import timedelta
            if data['start_time'] < datetime.now(timezone.utc) - timedelta(days=365):
                raise ValidationError({'start_time': 'Start time cannot be more than 1 year in the past'})


class ProcessTasksSchema(Schema):
    """Schema for processing natural language input"""

    text = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=5000),
        error_messages={'required': 'Text input is required'}
    )
    use_mock = fields.Boolean(load_default=False)

    @validates_schema
    def validate_process_tasks(self, data, **kwargs):
        """Ensure text is not just whitespace"""
        if 'text' in data and not data['text'].strip():
            raise ValidationError({'text': 'Text cannot be empty or just whitespace'})


class ExportSchema(Schema):
    """Schema for calendar export"""

    use_mock = fields.Boolean(load_default=False)
    calendar_id = fields.Str(load_default='primary')


class PaginationSchema(Schema):
    """Schema for pagination parameters"""

    page = fields.Int(validate=validate.Range(min=1), load_default=1)
    per_page = fields.Int(validate=validate.Range(min=1, max=100), load_default=20)
    sort_by = fields.Str(
        validate=validate.OneOf(['start_time', 'created_at', 'priority', 'title']),
        load_default='start_time'
    )
    order = fields.Str(validate=validate.OneOf(['asc', 'desc']), load_default='asc')
    filter_priority = fields.Str(validate=validate.OneOf(['high', 'medium', 'low']))
    filter_category = fields.Str(validate=validate.OneOf(['work', 'personal', 'health', 'social', 'learning', 'other']))
    filter_completed = fields.Boolean()
    search = fields.Str(validate=validate.Length(max=200))
