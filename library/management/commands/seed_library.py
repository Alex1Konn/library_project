from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
import random
from library.models import Instructor, Category, Course, Student, Enrollment


class Command(BaseCommand):
    help = 'Заполняет базу данных тестовыми данными для библиотеки курсов'

    def handle(self, *args, **options):
        self.stdout.write('🗑 Очистка старых данных...')
        Enrollment.objects.all().delete()
        Student.objects.all().delete()
        Course.objects.all().delete()
        Instructor.objects.all().delete()
        Category.objects.all().delete()

        self.stdout.write('📂 Создание категорий...')


        cat_prog, _ = Category.objects.get_or_create(
            name="Программирование",
            defaults={"description": "Все о коде"}
        )
        cat_python, _ = Category.objects.get_or_create(
            name="Python",
            defaults={"parent": cat_prog}
        )
        cat_django, _ = Category.objects.get_or_create(
            name="Django",
            defaults={"parent": cat_python}
        )
        cat_design, _ = Category.objects.get_or_create(
            name="Дизайн",
            defaults={"description": "Визуальное искусство"}
        )
        cat_ui, _ = Category.objects.get_or_create(
            name="UI/UX",
            defaults={"parent": cat_design}
        )

        self.stdout.write('‍🏫 Создание преподавателей...')
        instructors = [
            Instructor(first_name="Иван", last_name="Петров", email="ivan@test.com", specialization="Backend",
                       rating=4.8, start_date=date(2020, 1, 1)),
            Instructor(first_name="Анна", last_name="Смирнова", email="anna@test.com", specialization="Frontend",
                       rating=4.9, start_date=date(2019, 5, 15)),
            Instructor(first_name="Сергей", last_name="Волков", email="sergey@test.com", specialization="Data Science",
                       rating=4.5, start_date=date(2021, 3, 10)),
            Instructor(first_name="Мария", last_name="Соколова", email="maria@test.com", specialization="Design",
                       rating=5.0, start_date=date(2018, 11, 20)),
            Instructor(first_name="Дмитрий", last_name="Козлов", email="dmitry@test.com", specialization="DevOps",
                       rating=4.2, start_date=date(2022, 1, 5)),
        ]
        for inst in instructors:
            inst.save()

        self.stdout.write(' Создание курсов...')
        courses_data = [
            {"title": "Python для начинающих", "inst": instructors[0], "cat": cat_python, "level": "beginner",
             "price": 5000, "spots": 20},
            {"title": "Продвинутый Django", "inst": instructors[0], "cat": cat_django, "level": "advanced",
             "price": 15000, "spots": 10},
            {"title": "Основы JavaScript", "inst": instructors[1], "cat": cat_prog, "level": "beginner", "price": 6000,
             "spots": 25},
            {"title": "React в практике", "inst": instructors[1], "cat": cat_prog, "level": "intermediate",
             "price": 12000, "spots": 15},
            {"title": "Анализ данных на Python", "inst": instructors[2], "cat": cat_python, "level": "intermediate",
             "price": 10000, "spots": 12},
            {"title": "Машинное обучение", "inst": instructors[2], "cat": cat_prog, "level": "advanced", "price": 20000,
             "spots": 5},
            {"title": "Основы UI/UX дизайна", "inst": instructors[3], "cat": cat_ui, "level": "beginner", "price": 7000,
             "spots": 30},
            {"title": "Прототипирование в Figma", "inst": instructors[3], "cat": cat_ui, "level": "intermediate",
             "price": 9000, "spots": 20},
            {"title": "Docker и Kubernetes", "inst": instructors[4], "cat": cat_prog, "level": "advanced",
             "price": 18000, "spots": 8},
            {"title": "Git для команды", "inst": instructors[4], "cat": cat_prog, "level": "beginner", "price": 3000,
             "spots": 50},
        ]

        created_courses = []
        for data in courses_data:
            c = Course.objects.create(
                title=data["title"],
                instructor=data["inst"],
                category=data["cat"],
                description=f"Полный курс по теме: {data['title']}",
                duration_hours=random.randint(20, 100),
                level=data["level"],
                price=data["price"],
                is_published=True,
                spots=data["spots"]
            )
            created_courses.append(c)

        self.stdout.write('🎓 Создание студентов...')
        students = [
            Student(first_name="Алексей", last_name="Новиков", email="alex@test.com"),
            Student(first_name="Елена", last_name="Морозова", email="elena@test.com"),
            Student(first_name="Максим", last_name="Лебедев", email="max@test.com"),
            Student(first_name="Ольга", last_name="Кузнецова", email="olga@test.com"),
            Student(first_name="Павел", last_name="Семенов", email="pavel@test.com"),
            Student(first_name="Светлана", last_name="Васильева", email="sveta@test.com"),
            Student(first_name="Артем", last_name="Григорьев", email="artem@test.com"),
        ]
        for st in students:
            st.save()

        self.stdout.write(' Создание записей на курсы...')
        statuses = ['in_progress', 'completed', 'cancelled']
        count = 0
        for student in students:
            # Каждый студент записывается на 2-4 случайных курса
            num_courses = random.randint(2, 4)
            selected_courses = random.sample(created_courses, num_courses)

            for course in selected_courses:
                status = random.choice(statuses)
                progress = random.randint(10, 90) if status == 'in_progress' else (100 if status == 'completed' else 0)
                grade = random.randint(80, 100) if status == 'completed' else None

                Enrollment.objects.create(
                    student=student,
                    course=course,
                    status=status,
                    progress=progress,
                    grade=grade
                )
                count += 1

        self.stdout.write(self.style.SUCCESS(
            f'✅ Успешно создано: {count} записей, {len(created_courses)} курсов, {len(students)} студентов.'))