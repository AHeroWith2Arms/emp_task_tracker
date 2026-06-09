from django.contrib import admin

from tasks_app.models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'assignee', 'status', 'deadline', 'parent')
    search_fields = ('title', 'assignee__full_name')
    list_filter = ('status', 'deadline')
    raw_id_fields = ('parent', 'assignee')
