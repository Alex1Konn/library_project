from django.contrib import admin
from django.db.models import Count, Q
from .models import Instructor, Category, Course, Student, Enrollment


@admin.register(Instructor)
class InstructorAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'specialization', 'rating', 'is_active')
    list_filter = ('is_active', 'specialization')
    search_fields = ('first_name', 'last_name', 'email')

    @admin.display(description="ФИО")
    def full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'slug')
    prepopulated_fields = {'slug': ('name',)}


class EnrollmentInline(admin.TabularInline):
    model = Enrollment
    extra = 1
    readonly_fields = ('enrolled_at',)


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'instructor', 'category', 'level', 'price', 'is_published', 'available_spots')
    list_filter = ('level', 'is_published', 'category')
    search_fields = ('title', 'description')
    inlines = [EnrollmentInline]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _occupied_spots=Count(
                'enrollments',
                filter=Q(enrollments__status__in=['in_progress', 'completed'])
            )
        )

    @admin.display(description="Свободные места")
    def available_spots(self, obj):
        if obj.spots is None:
            return "Безлимит"
        return max(0, obj.spots - obj._occupied_spots)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'email', 'registration_date', 'courses_count')
    inlines = [EnrollmentInline]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(_courses_count=Count('courses'))

    @admin.display(description="ФИО")
    def full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"

    @admin.display(description="Кол-во курсов", ordering='_courses_count')
    def courses_count(self, obj):
        return obj._courses_count


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'status', 'progress', 'grade')
    list_filter = ('status', 'course__level')
    search_fields = ('student__first_name', 'student__last_name', 'course__title')
    raw_id_fields = ('student', 'course')
