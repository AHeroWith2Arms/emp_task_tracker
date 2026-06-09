from datetime import date

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from employees.models import Employee
from tasks_app.models import Task


class TaskAPITestCase(APITestCase):
    """Тесты CRUD API задач."""

    def setUp(self):
        self.employee = Employee.objects.create(
            full_name='Иванов Иван Иванович',
            position='Разработчик',
        )
        self.inactive_employee = Employee.objects.create(
            full_name='Неактивный Сотрудник',
            position='Стажёр',
            is_active=False,
        )
        self.task = Task.objects.create(
            title='Основная задача',
            assignee=self.employee,
            deadline=date(2026, 6, 15),
            status=Task.Status.PENDING,
        )
        self.list_url = reverse('task-list')
        self.detail_url = reverse('task-detail', kwargs={'pk': self.task.pk})

    def test_list_tasks(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_create_task(self):
        payload = {
            'title': 'Новая задача',
            'assignee': self.employee.pk,
            'deadline': '2026-07-01',
            'status': Task.Status.PENDING,
        }
        response = self.client.post(self.list_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Task.objects.count(), 2)

    def test_create_task_empty_title(self):
        payload = {
            'title': '   ',
            'deadline': '2026-07-01',
        }
        response = self.client.post(self.list_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_task_inactive_assignee(self):
        payload = {
            'title': 'Задача для неактивного',
            'assignee': self.inactive_employee.pk,
            'deadline': '2026-07-01',
        }
        response = self.client.post(self.list_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_task_self_parent(self):
        payload = {
            'title': 'Задача с собой как родителем',
            'parent': self.task.pk,
            'deadline': '2026-07-01',
        }
        response = self.client.post(self.list_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        child = Task.objects.get(title='Задача с собой как родителем')
        update_payload = {'parent': child.pk}
        response = self.client.patch(
            reverse('task-detail', kwargs={'pk': child.pk}),
            update_payload,
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_retrieve_task(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Основная задача')

    def test_update_task(self):
        payload = {'status': Task.Status.IN_PROGRESS}
        response = self.client.patch(self.detail_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.task.refresh_from_db()
        self.assertEqual(self.task.status, Task.Status.IN_PROGRESS)

    def test_delete_task(self):
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Task.objects.count(), 0)
