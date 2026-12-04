# Платформа онлайн-обучения (Django ORM & Models)

Учебный проект на Django 6.1, реализующий систему управления онлайн-курсами, преподавателями, студентами и записями на обучение с использованием сложного моделирования связей (ForeignKey, рекурсивные связи, ManyToMany с промежуточной моделью) и оптимизированных ORM-запросов.

---

## Структура проекта

* `library_project/` — конфигурация Django-проекта (`settings.py`, `urls.py`).
* `library/` — основное приложение:
  * `models.py` — модели данных (`Instructor`, `Category`, `Course`, `Student`, `Enrollment`).
  * `admin.py` — настройка панели администратора (поиск, фильтры, инлайны, оптимизация N+1 запросов).
  * `queries.py` — набор ORM-запросов для выборки, фильтрации, обновления данных и агрегации статистики.
  * `management/commands/seed_library.py` — пользовательская команда для заполнения базы тестовыми данными.

---

## Установка и запуск

### 1. Клонирование репозитория и настройка окружения

```bash
# Создание и активация виртуального окружения (Linux/macOS)
python3 -m venv venv
source venv/bin/activate

# Для Windows:
# python -m venv venv
# venv\Scripts\activate

# Установка Django
pip install django
```

### 2. Применение миграций

```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Заполнение базы тестовыми данными

Запустите management-команду для генерации категорий, преподавателей, курсов, студентов и записей на курсы:

```bash
python manage.py seed_library
```

### 4. Создание суперпользователя и запуск сервера

```bash
python manage.py createsuperuser
python manage.py runserver
```

После запуска панель администратора будет доступна по адресу: `http://127.0.0`

---

## Проверка ORM-запросов (`library/queries.py`)

Все функции выборки и агрегации можно протестировать через интерактивную консоль Django (`python manage.py shell`):

```python
from library.queries import (
    get_published_courses,
    get_courses_by_level,
    get_instructor_courses,
    get_popular_courses,
    get_student_active_courses,
    get_category_with_subcategories,
    get_expensive_courses,
    get_instructors_by_rating,
    get_courses_with_available_spots,
    update_enrollment_progress,
    complete_enrollment,
    get_student_statistics,
    get_instructor_statistics,
)

# 1. Получить все опубликованные курсы
print(get_published_courses())

# 2. Получить курсы начального уровня
print(get_courses_by_level('beginner'))

# 3. Получить все курсы преподавателя с ID=1
print(get_instructor_courses(1))

# 4. Получить популярные курсы (минимум 2 студента)
print(get_popular_courses(2))

# 5. Получить активные курсы студента с ID=1
print(get_student_active_courses(1))

# 6. Получить категорию с подкатегориями (ID=1)
cat = get_category_with_subcategories(1)
print(cat.name, list(cat.subcategories.all()))

# 7. Получить курсы дороже 10 000
print(get_expensive_courses(10000))

# 8. Получить преподавателей с рейтингом выше 4.5
print(get_instructors_by_rating(4.5))

# 9. Получить курсы со свободными местами
print(get_courses_with_available_spots())

# 10. Обновить прогресс записи с ID=1 до 75%
print(update_enrollment_progress(1, 75))

# 11. Завершить запись с ID=2 с оценкой 95
print(complete_enrollment(2, 95))

# 12. Получить статистику по студенту с ID=1
print(get_student_statistics(1))

# 13. Получить статистику по преподавателю с ID=1
print(get_instructor_statistics(1))
```

---

## Особенности реализации

1. **Автоматическая генерация `slug`:** в модели `Category` реализована встроенная транслитерация кириллических названий перед вызовом `slugify()`.
2. **Оптимизация запросов:** в админ-панели используется `annotate()` в `get_queryset()` для подсчёта свободных мест и количества курсов у студентов без возникновения проблемы N+1 запросов.
3. **Защита от дублирования:** на уровне базы данных добавлено ограничение `UniqueConstraint` на пару `(student, course)` в промежуточной модели `Enrollment`.
