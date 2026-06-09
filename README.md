# Трекер задач сотрудников

Серверное приложение на Django REST Framework для управления сотрудниками и задачами компании.

## Стек технологий

- Python 3.11
- Django 5 + Django REST Framework
- PostgreSQL
- drf-spectacular (OpenAPI / Swagger / ReDoc)
- Docker + Docker Compose
- Git

## Структура проекта

```
tracker/
├── config/              # Настройки Django-проекта
│   ├── settings.py
│   └── urls.py
├── employees/           # Приложение сотрудников (CRUD)
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   └── tests/
├── tasks_app/           # Приложение задач (CRUD + спец. эндпоинты)
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   ├── services.py
│   └── tests/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

## Модели данных

### Сотрудник (`Employee`)

| Поле        | Тип       | Описание           |
|-------------|-----------|--------------------|
| full_name   | string    | ФИО                |
| position    | string    | Должность          |
| email       | string    | Email (опционально)|
| is_active   | boolean   | Активен ли сотрудник|

### Задача (`Task`)

| Поле        | Тип       | Описание                              |
|-------------|-----------|---------------------------------------|
| title       | string    | Наименование                          |
| parent      | FK Task   | Родительская задача (зависимость)     |
| assignee    | FK Employee | Исполнитель                         |
| deadline    | date      | Срок выполнения                       |
| status      | choice    | `pending`, `in_progress`, `completed`, `cancelled` |
| description | text      | Описание (опционально)                |

## Установка и запуск (локально)

### 1. Клонирование и виртуальное окружение

```bash
git clone <repository-url>
cd tracker
python -m venv venv
source venv/bin/activate        # Linux/macOS
# или: venv\Scripts\activate    # Windows
pip install -r requirements.txt
```

### 2. Переменные окружения

```bash
cp .env.example .env
```

Отредактируйте `.env` при необходимости. Для локальной разработки без PostgreSQL:

```
USE_SQLITE=True
```

### 3. Миграции и запуск

```bash
python manage.py migrate
python manage.py runserver
```

Приложение будет доступно по адресу: http://127.0.0.1:8000/

## Запуск через Docker Compose

```bash
cp .env.example .env
docker compose up --build
```

Сервисы:
- **web** — Django-приложение на порту `8000`
- **db** — PostgreSQL на порту `5432`

## API

Базовый URL: `/api/`

### CRUD — Сотрудники

| Метод  | URL                    | Описание              |
|--------|------------------------|-----------------------|
| GET    | `/api/employees/`      | Список сотрудников    |
| POST   | `/api/employees/`      | Создать сотрудника    |
| GET    | `/api/employees/{id}/` | Получить сотрудника   |
| PUT    | `/api/employees/{id}/` | Обновить сотрудника   |
| PATCH  | `/api/employees/{id}/` | Частичное обновление  |
| DELETE | `/api/employees/{id}/` | Удалить сотрудника    |

### CRUD — Задачи

| Метод  | URL                | Описание           |
|--------|--------------------|--------------------|
| GET    | `/api/tasks/`      | Список задач       |
| POST   | `/api/tasks/`      | Создать задачу     |
| GET    | `/api/tasks/{id}/` | Получить задачу    |
| PUT    | `/api/tasks/{id}/` | Обновить задачу    |
| PATCH  | `/api/tasks/{id}/` | Частичное обновление |
| DELETE | `/api/tasks/{id}/` | Удалить задачу     |

### Специальные эндпоинты

#### Занятые сотрудники

```
GET /api/tasks/busy-employees/
```

Возвращает сотрудников с активными задачами (`in_progress`), отсортированных по убыванию количества активных задач.

Пример ответа:

```json
[
  {
    "id": 1,
    "full_name": "Иванов И.И.",
    "position": "Разработчик",
    "active_tasks_count": 3,
    "tasks": [
      {
        "id": 5,
        "title": "Задача 1",
        "status": "in_progress",
        "deadline": "2026-06-15"
      }
    ]
  }
]
```

#### Важные задачи

```
GET /api/tasks/important/
```

Возвращает задачи в статусе `pending`, от которых зависят задачи в статусе `in_progress`, с рекомендуемыми исполнителями:

- наименее загруженные сотрудники;
- исполнитель родительской задачи, если у него не более чем на 2 активные задачи больше, чем у наименее загруженного.

Пример ответа:

```json
[
  {
    "task": "Родительская задача",
    "deadline": "2026-06-10",
    "suggested_employees": ["Петров П.П.", "Сидоров С.С."]
  }
]
```

## Документация API (OpenAPI)

| URL                        | Описание          |
|----------------------------|-------------------|
| `/api/schema/`             | OpenAPI схема     |
| `/api/docs/swagger/`       | Swagger UI        |
| `/api/docs/redoc/`         | ReDoc             |

## Тестирование

```bash
# Запуск тестов
set USE_SQLITE=True          # Windows
# export USE_SQLITE=True       # Linux/macOS
python manage.py test

# Запуск с покрытием (минимум 75%)
coverage run --source='.' manage.py test
coverage report
```

## Примеры запросов

### Создать сотрудника

```bash
curl -X POST http://127.0.0.1:8000/api/employees/ \
  -H "Content-Type: application/json" \
  -d '{"full_name": "Иванов Иван", "position": "Разработчик"}'
```

### Создать задачу

```bash
curl -X POST http://127.0.0.1:8000/api/tasks/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Разработка API", "assignee": 1, "deadline": "2026-07-01", "status": "pending"}'
```

### Получить занятых сотрудников

```bash
curl http://127.0.0.1:8000/api/tasks/busy-employees/
```

### Получить важные задачи

```bash
curl http://127.0.0.1:8000/api/tasks/important/
```
