# students/urls.py
from django.urls import path
from .views import upload_data, student_dashboard, student_list, edit_student

app_name = 'students'

urlpatterns = [
    path('upload/', upload_data, name='upload'),
    path('dashboard/', student_list, name='student_list'),
    path('dashboard/<str:student_id>/', student_dashboard, name='student_dashboard'),
    path('dashboard/edit/<str:student_id>/', edit_student, name='edit_student'),]
