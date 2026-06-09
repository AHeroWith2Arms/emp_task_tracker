from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from tasks_app.models import Task
from tasks_app.serializers import (
    BusyEmployeeSerializer,
    ImportantTaskSerializer,
    TaskSerializer,
)
from tasks_app.services import get_busy_employees, get_important_tasks


class TaskViewSet(viewsets.ModelViewSet):
    """CRUD API для задач и специальные эндпоинты."""

    queryset = Task.objects.select_related(
        'assignee',
        'parent',
    ).all()
    serializer_class = TaskSerializer

    @extend_schema(
        responses=BusyEmployeeSerializer(many=True),
        description=(
            'Список сотрудников с активными задачами, '
            'отсортированный по количеству активных задач.'
        ),
    )
    @action(detail=False, methods=['get'], url_path='busy-employees')
    def busy_employees(self, request):
        data = get_busy_employees()
        serializer = BusyEmployeeSerializer(data, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @extend_schema(
        responses=ImportantTaskSerializer(many=True),
        description=(
            'Список важных задач с рекомендуемыми исполнителями.'
        ),
    )
    @action(detail=False, methods=['get'], url_path='important')
    def important_tasks(self, request):
        data = get_important_tasks()
        serializer = ImportantTaskSerializer(data, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
