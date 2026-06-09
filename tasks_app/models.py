from django.db import models

from employees.models import Employee


class Task(models.Model):
    """Модель задачи сотрудника."""

    class Status(models.TextChoices):
        PENDING = 'pending', 'Ожидает'
        IN_PROGRESS = 'in_progress', 'В работе'
        COMPLETED = 'completed', 'Завершена'
        CANCELLED = 'cancelled', 'Отменена'

    title = models.CharField('Наименование', max_length=255)
    parent = models.ForeignKey(
        'self',
        verbose_name='Родительская задача',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='children',
    )
    assignee = models.ForeignKey(
        Employee,
        verbose_name='Исполнитель',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tasks',
    )
    deadline = models.DateField('Срок')
    status = models.CharField(
        'Статус',
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    description = models.TextField('Описание', blank=True, default='')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)

    class Meta:
        verbose_name = 'Задача'
        verbose_name_plural = 'Задачи'
        ordering = ['deadline', 'title']

    def __str__(self):
        return self.title

    @property
    def is_active(self):
        return self.status == self.Status.IN_PROGRESS
