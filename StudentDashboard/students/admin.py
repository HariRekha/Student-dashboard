# students/admin.py
from django.contrib import admin
from django.contrib.admin import SimpleListFilter
from .models import Student, SILPoints, Semester1, Semester2, Semester3, Semester4, Semester5, Semester6, Semester7, Semester8, Course, Specialization


admin.site.register(Specialization)
# Custom filter for filtering by student regulation
class StudentRegulationFilter(SimpleListFilter):
    title = 'Student Regulation'
    parameter_name = 'student_regulation'

    def lookups(self, request, model_admin):
        # Return a list of tuples (value, verbose name) for the filter options
        regulations = set(
            Student.objects.values_list('regulation', flat=True)
        )
        return [(reg, reg) for reg in regulations if reg]

    def queryset(self, request, queryset):
        # Filter the queryset based on the value provided in the URL query
        if self.value():
            return queryset.filter(
                semester_object_id__in=Student.objects.filter(regulation=self.value()).values_list('id', flat=True)
            )
        return queryset

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'full_name', 'regulation', 'counselor_name', 'crt_status')
    search_fields = ('student_id', 'full_name', 'regulation')
    list_filter = ('regulation', 'crt_status')

@admin.register(SILPoints)
class SILPointsAdmin(admin.ModelAdmin):
    list_display = ('student', 'tech', 'lch', 'hwb', 'eso', 'iie')
    search_fields = ('student__student_id', 'student__full_name')

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('course_name', 'credits', 'grade', 'mode', 'code', 'category')
    search_fields = ('course_name', 'category', 'semester_content_type__name')
    list_filter = ('category', StudentRegulationFilter)

# Register each semester model with separate admin configurations
@admin.register(Semester1)
class Semester1Admin(admin.ModelAdmin):
    list_display = ('student', 'sgpa', 'cgpa')
    search_fields = ('student__student_id', 'student__full_name')

@admin.register(Semester2)
class Semester2Admin(admin.ModelAdmin):
    list_display = ('student', 'sgpa', 'cgpa')
    search_fields = ('student__student_id', 'student__full_name')

@admin.register(Semester3)
class Semester3Admin(admin.ModelAdmin):
    list_display = ('student', 'sgpa', 'cgpa')
    search_fields = ('student__student_id', 'student__full_name')

@admin.register(Semester4)
class Semester4Admin(admin.ModelAdmin):
    list_display = ('student', 'sgpa', 'cgpa')
    search_fields = ('student__student_id', 'student__full_name')

@admin.register(Semester5)
class Semester5Admin(admin.ModelAdmin):
    list_display = ('student', 'sgpa', 'cgpa')
    search_fields = ('student__student_id', 'student__full_name')

@admin.register(Semester6)
class Semester6Admin(admin.ModelAdmin):
    list_display = ('student', 'sgpa', 'cgpa')
    search_fields = ('student__student_id', 'student__full_name')

@admin.register(Semester7)
class Semester7Admin(admin.ModelAdmin):
    list_display = ('student', 'sgpa', 'cgpa')
    search_fields = ('student__student_id', 'student__full_name')

@admin.register(Semester8)
class Semester8Admin(admin.ModelAdmin):
    list_display = ('student', 'sgpa', 'cgpa')
    search_fields = ('student__student_id', 'student__full_name')
