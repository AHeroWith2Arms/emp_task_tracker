from datetime import date

from django.test import TestCase

from employees.models import Employee
from tasks_app.models import Task
from tasks_app.services import get_busy_employees, get_important_tasks


class BusyEmployeesServiceTestCase(TestCase):
    """Тесты сервиса занятых сотрудников."""

    def setUp(self):
        self.emp1 = Employee.objects.create(
            full_name='Иванов И.И.',
            position='Разработчик',
        )
        self.emp2 = Employee.objects.create(
            full_name='Петров П.П.',
            position='Аналитик',
        )
        self.emp3 = Employee.objects.create(
            full_name='Сидоров С.С.',
            position='Тестировщик',
        )

    def test_busy_employees_sorted_by_active_count(self):
        for i in range(3):
            Task.objects.create(
                title=f'Задача Иванов {i}',
                assignee=self.emp1,
                deadline=date(2026, 6, 10 + i),
                status=Task.Status.IN_PROGRESS,
            )
        for i in range(1):
            Task.objects.create(
                title=f'Задача Петров {i}',
                assignee=self.emp2,
                deadline=date(2026, 6, 20),
                status=Task.Status.IN_PROGRESS,
            )

        result = get_busy_employees()

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['full_name'], 'Иванов И.И.')
        self.assertEqual(result[0]['active_tasks_count'], 3)
        self.assertEqual(result[1]['full_name'], 'Петров П.П.')
        self.assertEqual(result[1]['active_tasks_count'], 1)

    def test_busy_employees_excludes_inactive(self):
        inactive = Employee.objects.create(
            full_name='Неактивный',
            position='Стажёр',
            is_active=False,
        )
        Task.objects.create(
            title='Задача неактивного',
            assignee=inactive,
            deadline=date(2026, 6, 15),
            status=Task.Status.IN_PROGRESS,
        )

        result = get_busy_employees()
        self.assertEqual(len(result), 0)

    def test_busy_employees_empty_when_no_active_tasks(self):
        Task.objects.create(
            title='Завершённая',
            assignee=self.emp1,
            deadline=date(2026, 6, 15),
            status=Task.Status.COMPLETED,
        )
        result = get_busy_employees()
        self.assertEqual(len(result), 0)


class ImportantTasksServiceTestCase(TestCase):
    """Тесты сервиса важных задач."""

    def setUp(self):
        self.least_loaded = Employee.objects.create(
            full_name='Мало задач',
            position='Разработчик',
        )
        self.busy = Employee.objects.create(
            full_name='Много задач',
            position='Разработчик',
        )
        self.parent_assignee = Employee.objects.create(
            full_name='Родительский исполнитель',
            position='Аналитик',
        )

    def test_important_tasks_basic(self):
        parent = Task.objects.create(
            title='Родительская задача',
            assignee=self.parent_assignee,
            deadline=date(2026, 6, 10),
            status=Task.Status.PENDING,
        )
        Task.objects.create(
            title='Дочерняя в работе',
            parent=parent,
            assignee=self.busy,
            deadline=date(2026, 6, 15),
            status=Task.Status.IN_PROGRESS,
        )
        Task.objects.create(
            title='Активная задача busy',
            assignee=self.busy,
            deadline=date(2026, 6, 12),
            status=Task.Status.IN_PROGRESS,
        )

        result = get_important_tasks()

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['task'], 'Родительская задача')
        self.assertEqual(result[0]['deadline'], date(2026, 6, 10))
        self.assertIn('Мало задач', result[0]['suggested_employees'])
        self.assertIn(
            'Родительский исполнитель',
            result[0]['suggested_employees'],
        )

    def test_parent_assignee_excluded_when_overloaded(self):
        parent = Task.objects.create(
            title='Блокирующая задача',
            assignee=self.parent_assignee,
            deadline=date(2026, 6, 10),
            status=Task.Status.PENDING,
        )
        Task.objects.create(
            title='Зависимая задача',
            parent=parent,
            assignee=self.busy,
            deadline=date(2026, 6, 15),
            status=Task.Status.IN_PROGRESS,
        )
        for i in range(4):
            Task.objects.create(
                title=f'Задача родителя {i}',
                assignee=self.parent_assignee,
                deadline=date(2026, 6, 11 + i),
                status=Task.Status.IN_PROGRESS,
            )

        result = get_important_tasks()

        self.assertEqual(len(result), 1)
        self.assertIn('Мало задач', result[0]['suggested_employees'])
        self.assertNotIn(
            'Родительский исполнитель',
            result[0]['suggested_employees'],
        )

    def test_no_important_tasks_when_parent_in_progress(self):
        parent = Task.objects.create(
            title='Родитель в работе',
            assignee=self.parent_assignee,
            deadline=date(2026, 6, 10),
            status=Task.Status.IN_PROGRESS,
        )
        Task.objects.create(
            title='Дочерняя',
            parent=parent,
            assignee=self.busy,
            deadline=date(2026, 6, 15),
            status=Task.Status.IN_PROGRESS,
        )

        result = get_important_tasks()
        self.assertEqual(len(result), 0)
