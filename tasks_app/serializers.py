from rest_framework import serializers

from tasks_app.models import Task


class TaskSerializer(serializers.ModelSerializer):
    """Сериализатор для CRUD операций с задачами."""

    assignee_name = serializers.CharField(
        source='assignee.full_name',
        read_only=True,
    )
    parent_title = serializers.CharField(
        source='parent.title',
        read_only=True,
    )

    class Meta:
        model = Task
        fields = [
            'id',
            'title',
            'parent',
            'parent_title',
            'assignee',
            'assignee_name',
            'deadline',
            'status',
            'description',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'id',
            'created_at',
            'updated_at',
            'assignee_name',
            'parent_title',
        ]

    def validate_title(self, value):
        if not value.strip():
            raise serializers.ValidationError(
                'Наименование задачи не может быть пустым.',
            )
        return value.strip()

    def validate_parent(self, value):
        if value is None:
            return value

        instance = getattr(self, 'instance', None)
        if instance and value.pk == instance.pk:
            raise serializers.ValidationError(
                'Задача не может быть родителем самой себе.',
            )
        return value

    def validate_assignee(self, value):
        if value is not None and not value.is_active:
            raise serializers.ValidationError(
                'Нельзя назначить неактивного сотрудника.',
            )
        return value

class BusyEmployeeTaskSerializer(serializers.Serializer):
    """Краткая информация о задаче для эндпоинта занятых сотрудников."""

    id = serializers.IntegerField()
    title = serializers.CharField()
    status = serializers.CharField()
    deadline = serializers.DateField()


class BusyEmployeeSerializer(serializers.Serializer):
    """Сотрудник с активными задачами."""

    id = serializers.IntegerField()
    full_name = serializers.CharField()
    position = serializers.CharField()
    active_tasks_count = serializers.IntegerField()
    tasks = BusyEmployeeTaskSerializer(many=True)


class ImportantTaskSerializer(serializers.Serializer):
    """Важная задача с рекомендуемыми исполнителями."""

    task = serializers.CharField()
    deadline = serializers.DateField()
    suggested_employees = serializers.ListField(
        child=serializers.CharField(),
    )
