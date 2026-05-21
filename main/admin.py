from django.contrib import admin
from .models import Category, Task, SubTask, Profile, Reminder, ActivityLog


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'color', 'user', 'task_count', 'created_at']
    list_filter = ['user', 'created_at']
    search_fields = ['name']


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'priority', 'is_completed', 'due_date', 'category']
    list_filter = ['is_completed', 'priority', 'category', 'repeat']
    search_fields = ['title', 'description']
    list_editable = ['is_completed', 'priority']
    date_hierarchy = 'created_at'


@admin.register(SubTask)
class SubTaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'task', 'is_completed', 'created_at']
    list_filter = ['is_completed']
    search_fields = ['title']


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'theme', 'email_notifications']
    list_filter = ['theme', 'email_notifications']
    search_fields = ['user__username']


@admin.register(Reminder)
class ReminderAdmin(admin.ModelAdmin):
    list_display = ['task', 'remind_at', 'reminder_type', 'is_sent']
    list_filter = ['is_sent', 'reminder_type']


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'task_title', 'created_at']
    list_filter = ['action', 'user']
    search_fields = ['task_title']
    date_hierarchy = 'created_at'