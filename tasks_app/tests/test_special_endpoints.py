from datetime import date

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from employees.models import Employee
from tasks_app.models import Task


class SpecialEndpointsTestCase(APITestCase):
    """Тесты специальных эндпоинтов."""

    def setUp(self):
        self.employee = Employee.objects.create(
            full_name='Иванов И.И.',
            position='Разработчик',
        )
        self.busy_url = reverse('task-busy-employees')
        self.important_url = reverse('task-important-tasks')

    def test_busy_employees_endpoint(self):
        Task.objects.create(
            title='Активная задача',
            assignee=self.employee,
            deadline=date(2026, 6, 15),
            status=Task.Status.IN_PROGRESS,
        )

        response = self.client.get(self.busy_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['full_name'], 'Иванов И.И.')
        self.assertEqual(response.data[0]['active_tasks_count'], 1)

    def test_important_tasks_endpoint(self):
        parent = Task.objects.create(
            title='Важная родительская',
            deadline=date(2026, 6, 10),
            status=Task.Status.PENDING,
        )
        Task.objects.create(
            title='Дочерняя в работе',
            parent=parent,
            assignee=self.employee,
            deadline=date(2026, 6, 20),
            status=Task.Status.IN_PROGRESS,
        )

        response = self.client.get(self.important_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['task'], 'Важная родительская')
        self.assertIn('suggested_employees', response.data[0])
