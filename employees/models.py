from django.db import models


class Employee(models.Model):
    """Модель сотрудника компании."""

    full_name = models.CharField('ФИО', max_length=255)
    position = models.CharField('Должность', max_length=255)
    email = models.EmailField('Email', blank=True, default='')
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)

    class Meta:
        verbose_name = 'Сотрудник'
        verbose_name_plural = 'Сотрудники'
        ordering = ['full_name']

    def __str__(self):
        return f'{self.full_name} ({self.position})'

    @property
    def active_tasks_count(self):
        from tasks_app.models import Task

        return Task.objects.filter(
            assignee=self,
            status=Task.Status.IN_PROGRESS,
        ).count()
