from django.db.models import Count, Avg, Q, F
from django.shortcuts import get_object_or_404
from .models import Instructor, Category, Course, Student, Enrollment


def get_published_courses():
    """Все опубликованные курсы."""
    return Course.objects.filter(is_published=True)


def get_courses_by_level(level):
    """Курсы определенного уровня."""
    return Course.objects.filter(level=level)


def get_instructor_courses(instructor_id):
    """Все курсы преподавателя."""
    return Course.objects.filter(instructor_id=instructor_id)


def get_popular_courses(min_students):
    """Курсы с количеством активных/завершивших студентов >= min_students."""
    return Course.objects.annotate(
        active_students_count=Count(
            'enrollments',
            filter=Q(enrollments__status__in=['in_progress', 'completed'])
        )
    ).filter(active_students_count__gte=min_students)


def get_student_active_courses(student_id):
    """Активные курсы студента (статус 'в процессе')."""
    return Course.objects.filter(
        enrollments__student_id=student_id,
        enrollments__status='in_progress'
    )


def get_category_with_subcategories(category_id):
    """Категория со всеми прямыми подкатегориями."""
    return Category.objects.prefetch_related('subcategories').get(id=category_id)


def get_expensive_courses(min_price):
    """Курсы дороже указанной цены."""
    return Course.objects.filter(price__gt=min_price)


def get_instructors_by_rating(min_rating):
    """Преподаватели с рейтингом выше указанного."""
    return Instructor.objects.filter(rating__gt=min_rating)


def get_courses_with_available_spots():
    """Курсы, где есть свободные места (или места не ограничены)."""
    return Course.objects.annotate(
        occupied_spots=Count(
            'enrollments',
            filter=Q(enrollments__status__in=['in_progress', 'completed'])
        )
    ).filter(
        Q(spots__isnull=True) | Q(spots__gt=F('occupied_spots'))
    )


def update_enrollment_progress(enrollment_id, progress):
    """Обновить прогресс записи."""
    enrollment = get_object_or_404(Enrollment, id=enrollment_id)
    enrollment.progress = progress
    enrollment.save(update_fields=['progress'])
    return enrollment


def complete_enrollment(enrollment_id, grade):
    """Завершить прохождение курса с оценкой."""
    enrollment = get_object_or_404(Enrollment, id=enrollment_id)
    enrollment.status = 'completed'
    enrollment.progress = 100
    enrollment.grade = grade
    enrollment.save(update_fields=['status', 'progress', 'grade'])
    return enrollment


def get_student_statistics(student_id):
    """Статистика студента: количество курсов, завершенных курсов, средняя оценка."""
    student = get_object_or_404(Student, id=student_id)
    stats = student.enrollments.aggregate(
        total_courses=Count('id'),
        completed_courses=Count('id', filter=Q(status='completed')),
        average_grade=Avg('grade', filter=Q(status='completed', grade__isnull=False))
    )
    return {
        'student': str(student),
        'total_courses': stats['total_courses'],
        'completed_courses': stats['completed_courses'],
        'average_grade': round(stats['average_grade'], 2) if stats['average_grade'] is not None else None
    }


def get_instructor_statistics(instructor_id):
    """
    Статистика преподавателя: количество курсов, уникальных студентов,
    средний рейтинг курсов (на основе оценок студентов).
    """
    instructor = get_object_or_404(Instructor, id=instructor_id)
    courses_qs = instructor.courses.all()

    total_courses = courses_qs.count()
    total_students = Student.objects.filter(
        enrollments__course__instructor=instructor,
        enrollments__status__in=['in_progress', 'completed']
    ).distinct().count()

    avg_grade = Enrollment.objects.filter(
        course__instructor=instructor,
        status='completed',
        grade__isnull=False
    ).aggregate(avg=Avg('grade'))['avg']

    return {
        'instructor': str(instructor),
        'total_courses': total_courses,
        'total_students': total_students,
        'average_course_grade': round(avg_grade, 2) if avg_grade is not None else None,
        'instructor_rating': float(instructor.rating)
    }
