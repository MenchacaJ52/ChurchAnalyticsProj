from django.contrib import admin

from .models import AttendanceRecord, Service


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ["name", "church", "day_of_week", "start_time", "is_active"]
    list_filter = ["church", "day_of_week", "is_active"]
    search_fields = ["name"]


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ["service", "date", "headcount", "recorded_by", "created_at"]
    list_filter = ["service__church", "service", "date"]
    search_fields = ["service__name", "notes"]
    autocomplete_fields = ["service", "recorded_by"]
