from rest_framework import serializers

from employees.models import Employee


class EmployeeSerializer(serializers.ModelSerializer):
    """Сериализатор для CRUD операций с сотрудниками."""

    active_tasks_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Employee
        fields = [
            'id',
            'full_name',
            'position',
            'email',
            'is_active',
            'active_tasks_count',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'created_at',
            'updated_at',
            'active_tasks_count',
        ]

    def validate_full_name(self, value):
        if not value.strip():
            raise serializers.ValidationError('ФИО не может быть пустым.')
        return value.strip()

    def validate_position(self, value):
        if not value.strip():
            raise serializers.ValidationError('Должность не может быть пустой.')
        return value.strip()
