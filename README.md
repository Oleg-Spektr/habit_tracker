# Трекер полезных привычек (Atomic Habits Backend)

Бэкенд-часть SPA веб-приложения для формирования полезных привычек по мотивам книги Джеймса Клира «Атомные привычки».

## Стек технологий
* Python 3, Django 5, Django REST Framework
* PostgreSQL
* JWT-аутентификация (`djangorestframework-simplejwt`)
* Celery + Redis + `django-celery-beat` (периодическая рассылка уведомлений)
* Telegram Bot API
* Swagger / Redoc (`drf-yasg`)

## Установка и запуск

1. **Клонируйте репозиторий и создайте виртуальное окружение:**
   ```bash
   git clone <URL_вашего_репозитория>
   cd habit_tracker
   python -m venv .venv
   # Активация для Windows:
   .venv\Scripts\activate
   # Активация для Linux/macOS:
   source .venv/bin/activate
   ```

2. **Установите зависимости:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Настройте переменные окружения:**
   Создайте файл `.env` в корне проекта на основе `.env.template` и заполните значения (секретный ключ, данные PostgreSQL, Redis и токен бота от `@BotFather`).

4. **Примените миграции и запустите сервер:**
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

5. **Запустите Redis, Celery Worker и Celery Beat (в отдельных терминалах):**
   ```bash
   # Для Windows:
   celery -A config worker -l info --pool=solo --without-mingle --without-gossip
   celery -A config beat -l info
   ```

## Документация API
После запуска сервера интерактивная документация доступна по локальным адресам:
* Swagger UI: `http://localhost:8000/swagger/`
* Redoc: `http://localhost:8000/redoc/`

## Тестирование и проверка стиля кода (PEP 8)
```bash
coverage run --source='.' manage.py test
coverage report
flake8 .
```
