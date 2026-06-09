from django.contrib import admin

from employees.models import Employee


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'position', 'email', 'is_active')
    search_fields = ('full_name', 'position', 'email')
    list_filter = ('is_active', 'position')
