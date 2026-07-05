# django_project — REST API для статей (wiki)

Учебный проект: REST API на Django + Django REST Framework с токен-аутентификацией через djoser.
Пользователи могут регистрироваться, публиковать статьи и управлять только своими статьями.

## Стек

- Python 3
- Django 4.2
- Django REST Framework
- djoser (регистрация и токен-аутентификация)
- SQLite

## Запуск

```bash
git clone git@github.com:DanilaMalkin/django_project.git
cd django_project
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd statiy
python manage.py migrate
python manage.py runserver
```

Тесты:

```bash
python manage.py test wiki
```

## API

| Метод | URL | Описание |
|---|---|---|
| POST | `/api/v1/auth/users/` | Регистрация (`username`, `password`) |
| POST | `/auth/token/login/` | Получение токена (`username`, `password`) |
| GET | `/api/v1/articles/` | Все опубликованные статьи |
| POST | `/api/v1/articles/` | Создать статью (нужен токен, владелец ставится автоматически) |
| GET | `/api/v1/myarticles/` | Свои статьи (нужен токен) |
| GET/PUT/PATCH | `/api/v1/articlesfound/<id>/` | Просмотр / изменение статьи (менять может только владелец) |
| DELETE | `/api/v1/articlesdelete/<id>/` | Удаление статьи (только владелец) |
| GET | `/api/v1/articlessearch/<owner_id>/` | Статьи конкретного пользователя |

Авторизация запросов — заголовок:

```
Authorization: Token <ваш_токен>
```

## Тестовые данные

В `db.sqlite3` есть тестовые пользователи `root` и `danila` (пароль `1234`) — только для локальной проверки.
