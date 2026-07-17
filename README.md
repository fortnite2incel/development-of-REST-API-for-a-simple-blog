посты, комментарии, JWT-аутентификация.

## Стек

- Python 3.12, Django 6
- Django REST Framework
- SimpleJWT (JWT-аутентификация)
- drf-spectacular (OpenAPI-схема, Swagger/ReDoc)
- SQLite по умолчанию / PostgreSQL опционально

## Модели

- **User** — стандартная модель Django (`django.contrib.auth.User`)
- **Post**: `id`, `author (FK User)`, `title`, `body`, `created_at`, `updated_at`, `is_published`
- **Comment**: `id`, `post (FK Post)`, `author (FK User)`, `body`, `created_at`, `updated_at`, `is_approved`

## Как запустить

```bash
# 1. Клонировать репозиторий и перейти в папку проекта
git clone <URL_РЕПОЗИТОРИЯ>
cd blog_api

# 2. Создать и активировать виртуальное окружение
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Настроить переменные окружения
cp .env.example .env
# при необходимости отредактировать .env (SECRET_KEY, БД и т.д.)

# 5. Применить миграции
python manage.py migrate

# 6. (опционально) создать суперпользователя для доступа в /admin/
python manage.py createsuperuser

# 7. Запустить сервер разработки
python manage.py runserver
```

Проект доступен на `http://127.0.0.1:8000/`.

### Использование PostgreSQL (бонус)

По умолчанию используется SQLite — ничего дополнительно настраивать не нужно.
Чтобы переключиться на PostgreSQL, в `.env` установите:

```
DB_ENGINE=postgres
DB_NAME=blog_api
DB_USER=<ваш_пользователь>
DB_PASSWORD=<ваш_пароль>
DB_HOST=localhost
DB_PORT=5432
```

и убедитесь, что база данных `blog_api` уже создана в PostgreSQL, после чего выполните `python manage.py migrate`.

## Документация API

После запуска сервера доступны:

- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- ReDoc: `http://127.0.0.1:8000/api/redoc/`
- Сырая OpenAPI-схема: `http://127.0.0.1:8000/api/schema/`

## Аутентификация

JWT через `djangorestframework-simplejwt`.

| Метод | Эндпоинт                     | Описание                                  |
|-------|-------------------------------|--------------------------------------------|
| POST  | `/api/v1/auth/register/`      | Регистрация нового пользователя            |
| POST  | `/api/v1/auth/token/`         | Получить пару access/refresh токенов       |
| POST  | `/api/v1/auth/token/refresh/` | Обновить access-токен по refresh-токену    |

Авторизованные запросы должны содержать заголовок:

```
Authorization: Bearer <access_token>
```

## Эндпоинты

| Метод         | Эндпоинт                          | Доступ                          | Описание                              |
|---------------|------------------------------------|----------------------------------|----------------------------------------|
| GET           | `/api/v1/posts/`                  | Все (гости видят только `is_published=True`) | Список постов с пагинацией |
| POST          | `/api/v1/posts/`                  | Авторизованные                   | Создать пост (автор = текущий пользователь) |
| GET           | `/api/v1/posts/{id}/`             | Все (с учётом видимости)         | Детали поста                          |
| PUT/PATCH     | `/api/v1/posts/{id}/`             | Только автор поста                | Обновить пост                         |
| DELETE        | `/api/v1/posts/{id}/`             | Только автор поста                | Удалить пост                          |
| GET           | `/api/v1/posts/{id}/comments/`    | Все                               | Список комментариев к посту, с пагинацией |
| POST          | `/api/v1/posts/{id}/comments/`    | Авторизованные                   | Добавить комментарий (автор = текущий пользователь) |
| PUT/PATCH     | `/api/v1/comments/{id}/`          | Только автор комментария          | Обновить комментарий                  |
| DELETE        | `/api/v1/comments/{id}/`          | Только автор комментария          | Удалить комментарий                   |

Список постов и комментариев поддерживает пагинацию (`?page=`), поиск (`?search=`) по `title`/`body` и сортировку (`?ordering=created_at`).

## Права доступа

- Гостям доступно только чтение опубликованных постов (`is_published=True`) и их комментариев.
- Авторизованный пользователь дополнительно видит свои собственные посты, включая неопубликованные.
- Изменять и удалять пост или комментарий может только его автор (проверяется через `IsAuthorOrReadOnly`).

## Пример запросов (curl)

```bash
# Регистрация
curl -X POST http://127.0.0.1:8000/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@example.com","password":"StrongPass123!"}'

# Получить токен
curl -X POST http://127.0.0.1:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","password":"StrongPass123!"}'

# Создать пост
curl -X POST http://127.0.0.1:8000/api/v1/posts/ \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"title":"Hello world","body":"My first post","is_published":true}'
```

## Структура проекта

```
blog_api/
├── config/          # настройки проекта, корневой urls.py
├── posts/           # модели Post/Comment, сериализаторы, views, права доступа
├── users/           # регистрация пользователей, JWT-эндпоинты
├── manage.py
├── requirements.txt
├── .env.example
└── README.md
```
