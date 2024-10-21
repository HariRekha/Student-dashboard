# students/models.py
from django.db import models
import datetime

class Specialization(models.Model):
    specialization = models.CharField(max_length=100)
    YEAR_CHOICES = [(f'y{year}', f'y{year}') for year in range(21, datetime.datetime.now().year - 2000 + 1)]
    year = models.CharField(max_length=3, choices=YEAR_CHOICES)

    def __str__(self):
        return f"{self.specialization} - {self.year}"

class Student(models.Model):
    student_id = models.CharField(max_length=20, primary_key=True)
    full_name = models.CharField(max_length=100)
    regulation = models.CharField(max_length=50)
    counselor_name = models.CharField(max_length=100)
    Specialization = models.CharField(max_length=50,null=True)
    Hostler = models.CharField(max_length=100, null=True)
    crt_status = models.CharField(max_length=50)
    hobbies_and_interests = models.TextField(blank=True, null=True)
    contact = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return self.full_name

class SILPoints(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    tech = models.IntegerField()
    lch = models.IntegerField()
    hwb = models.IntegerField()
    eso = models.IntegerField()
    iie = models.IntegerField()

    def __str__(self):
        return f"SIL Points for {self.student.full_name}"

# Models for each semester
class Semester1(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    sgpa = models.FloatField()
    cgpa = models.FloatField()

    def __str__(self):
        return f"Semester 1 for {self.student.full_name}"

class Semester2(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    sgpa = models.FloatField()
    cgpa = models.FloatField()

    def __str__(self):
        return f"Semester 2 for {self.student.full_name}"

class Semester3(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    sgpa = models.FloatField()
    cgpa = models.FloatField()

    def __str__(self):
        return f"Semester 3 for {self.student.full_name}"

class Semester4(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    sgpa = models.FloatField()
    cgpa = models.FloatField()

    def __str__(self):
        return f"Semester 4 for {self.student.full_name}"

class Semester5(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    sgpa = models.FloatField()
    cgpa = models.FloatField()

    def __str__(self):
        return f"Semester 5 for {self.student.full_name}"

class Semester6(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    sgpa = models.FloatField()
    cgpa = models.FloatField()

    def __str__(self):
        return f"Semester 6 for {self.student.full_name}"

class Semester7(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    sgpa = models.FloatField()
    cgpa = models.FloatField()

    def __str__(self):
        return f"Semester 7 for {self.student.full_name}"

class Semester8(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    sgpa = models.FloatField()
    cgpa = models.FloatField()

    def __str__(self):
        return f"Semester 8 for {self.student.full_name}"

# models.py
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models

class Course(models.Model):
    course_name = models.CharField(max_length=255)
    credits = models.IntegerField(default=0)
    grade = models.CharField(max_length=2, default='N/A')
    mode = models.CharField(max_length=50, default='N/A')
    code = models.CharField(max_length=50, blank=True)
    category = models.CharField(max_length=50, default='General')
    attendance = models.FloatField(default=0)
    backlog = models.CharField(max_length=50, blank=True)

    # Generic relation to handle different semester models
    semester_content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    semester_object_id = models.PositiveIntegerField()
    semester = GenericForeignKey('semester_content_type', 'semester_object_id')

    def __str__(self):
        return f"{self.course_name} - {self.code}"


# class CourseOptions(models.Model):
#     course_name = models.CharField(max_length=255, unique=True)
#     credits = models.IntegerField(default=0)
#     mode = models.CharField(max_length=50, default='N/A')
#     code = models.CharField(max_length=50, blank=True)
#     category = models.CharField(max_length=50, default='General')
#
#     def __str__(self):
#         return self.course_name