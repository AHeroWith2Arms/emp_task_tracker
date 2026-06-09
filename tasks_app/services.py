from collections import defaultdict

from django.db.models import Count

from employees.models import Employee
from tasks_app.models import Task


def get_active_task_counts():
    """Возвращает словарь {employee_id: количество активных задач}."""
    counts = defaultdict(int)

    rows = (
        Task.objects.filter(status=Task.Status.IN_PROGRESS, assignee__isnull=False)
        .values('assignee_id')
        .annotate(count=Count('id'))
    )
    for row in rows:
        counts[row['assignee_id']] = row['count']

    return counts


def get_busy_employees():
    """
    Возвращает список сотрудников с активными задачами,
    отсортированный по убыванию количества активных задач.
    """
    active_tasks = (
        Task.objects.filter(
            status=Task.Status.IN_PROGRESS,
            assignee__isnull=False,
            assignee__is_active=True,
        )
        .select_related('assignee')
        .order_by('deadline')
    )

    employees_map = {}
    for task in active_tasks:
        employee = task.assignee
        if employee.id not in employees_map:
            employees_map[employee.id] = {
                'id': employee.id,
                'full_name': employee.full_name,
                'position': employee.position,
                'active_tasks_count': 0,
                'tasks': [],
            }
        employees_map[employee.id]['active_tasks_count'] += 1
        employees_map[employee.id]['tasks'].append({
            'id': task.id,
            'title': task.title,
            'status': task.status,
            'deadline': task.deadline,
        })

    result = sorted(
        employees_map.values(),
        key=lambda item: item['active_tasks_count'],
        reverse=True,
    )
    return result


def _get_least_loaded_employees(active_counts):
    """Возвращает сотрудников с минимальной загрузкой."""
    active_employees = Employee.objects.filter(is_active=True)
    if not active_employees.exists():
        return [], 0

    min_count = None
    for employee in active_employees:
        count = active_counts.get(employee.id, 0)
        if min_count is None or count < min_count:
            min_count = count

    least_loaded = [
        employee
        for employee in active_employees
        if active_counts.get(employee.id, 0) == min_count
    ]
    return least_loaded, min_count


def _find_suggested_employees(task, active_counts, min_count):
    """
    Находит сотрудников, которые могут взять важную задачу:
    - наименее загруженные;
    - исполнитель родительской задачи, если у него не более чем на 2
      активные задачи больше, чем у наименее загруженного.
    """
    suggested = set()
    least_loaded, _ = _get_least_loaded_employees(active_counts)

    for employee in least_loaded:
        suggested.add(employee.full_name)

    if task.parent and task.parent.assignee and task.parent.assignee.is_active:
        parent_assignee = task.parent.assignee
        parent_count = active_counts.get(parent_assignee.id, 0)
        if parent_count <= min_count + 2:
            suggested.add(parent_assignee.full_name)

    return sorted(suggested)


def get_important_tasks():
    """
    Возвращает задачи, которые не взяты в работу, но от которых зависят
    другие задачи, уже взятые в работу, с рекомендуемыми исполнителями.
    """
    important_tasks = (
        Task.objects.filter(
            status=Task.Status.PENDING,
            children__status=Task.Status.IN_PROGRESS,
        )
        .select_related('parent', 'parent__assignee')
        .distinct()
        .order_by('deadline')
    )

    active_counts = get_active_task_counts()
    _, min_count = _get_least_loaded_employees(active_counts)

    result = []
    for task in important_tasks:
        suggested = _find_suggested_employees(task, active_counts, min_count)
        result.append({
            'task': task.title,
            'deadline': task.deadline,
            'suggested_employees': suggested,
        })

    return result
