from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from employees.models import Employee
from tasks_app.models import Task


class EmployeeAPITestCase(APITestCase):
    """Тесты CRUD API сотрудников."""

    def setUp(self):
        self.employee = Employee.objects.create(
            full_name='Иванов Иван Иванович',
            position='Разработчик',
            email='ivanov@example.com',
        )
        self.list_url = reverse('employee-list')
        self.detail_url = reverse(
            'employee-detail',
            kwargs={'pk': self.employee.pk},
        )

    def test_list_employees(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 1)

    def test_create_employee(self):
        payload = {
            'full_name': 'Петров Петр Петрович',
            'position': 'Аналитик',
            'email': 'petrov@example.com',
        }
        response = self.client.post(self.list_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Employee.objects.count(), 2)

    def test_create_employee_validation_empty_name(self):
        payload = {
            'full_name': '   ',
            'position': 'Аналитик',
        }
        response = self.client.post(self.list_url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_retrieve_employee(self):
        response = self.client.get(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data['full_name'],
            'Иванов Иван Иванович',
        )

    def test_update_employee(self):
        payload = {'position': 'Старший разработчик'}
        response = self.client.patch(
            self.detail_url,
            payload,
            format='json',
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.employee.refresh_from_db()
        self.assertEqual(self.employee.position, 'Старший разработчик')

    def test_delete_employee(self):
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Employee.objects.count(), 0)

    def test_active_tasks_count(self):
        Task.objects.create(
            title='Задача 1',
            assignee=self.employee,
            deadline='2026-06-15',
            status=Task.Status.IN_PROGRESS,
        )
        response = self.client.get(self.detail_url)
        self.assertEqual(response.data['active_tasks_count'], 1)
