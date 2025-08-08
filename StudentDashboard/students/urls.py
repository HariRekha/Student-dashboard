# students/urls.py
from django.urls import path
from .views import upload_data, student_dashboard, dashboard, upload_csv, upload_attendance, specialization_students,download_specialization_csv, download_template,download_csv_templates,unique_courses_view,students_in_course_view
app_name = 'students'

urlpatterns = [

    path('students/upload/', upload_data, name='upload'),
    path('', dashboard, name='student_list'),
    path('dashboard/<str:student_id>/', student_dashboard, name='student_dashboard'),
    path('upload-csv/', upload_csv, name='upload_csv'),
    # path('dashboard/edit/<str:student_id>/', edit_student, name='edit_student'),
path('upload-attendance/', upload_attendance, name='upload_attendance'),
path('specialization/<str:specialization>/<str:year>/', specialization_students, name='specialization_students'),
path('download_csv/<str:specialization>/<str:year>/', download_specialization_csv, name='download_specialization_csv'),
    path('download-template/', download_template, name='download_template'),
path('download_csv_templates/<int:file_number>/', download_csv_templates, name='download_csv'),
path('unique-courses/<str:batch>/', unique_courses_view, name='unique_courses'),
path('students-in-course/<str:course_code>/<str:batch>/', students_in_course_view, name='students_in_course'),



  ]
