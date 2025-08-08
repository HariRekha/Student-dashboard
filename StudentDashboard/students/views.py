# students/views.py
from collections import Counter
from django.contrib.contenttypes.models import ContentType
from django.shortcuts import render, get_object_or_404, HttpResponse, Http404
from django.http import JsonResponse
from .forms import CSVUploadForm
import pandas as pd
from .models import Student, SILPoints, Semester1, Semester2, Semester3, Semester4, Semester5, Semester6, Semester7, Semester8, Course, Specialization
from django.utils.timezone import now
from django.views.decorators.csrf import csrf_exempt
import io
import csv
from django.conf import settings
import os
from django.db.models import Count
from django.db.models import Q


@csrf_exempt
def upload_csv(request):
    # Calculate year choices dynamically
    current_year = now().year - 2000
    YEAR_CHOICES = [(f'y{year}', f'y{year}') for year in range(21, current_year + 1)]

    if request.method == 'POST' and request.FILES.get('csv_file'):
        csv_file = request.FILES['csv_file']
        selected_year = request.POST.get('year')

        if not selected_year:
            return JsonResponse({"error": "Year must be selected."}, status=400)

        try:
            # Read the CSV file using pandas
            df = pd.read_csv(io.StringIO(csv_file.read().decode('utf-8')))

            # Validate CSV content
            if 'Specialization' not in df.columns:
                return JsonResponse({"error": "CSV must contain a 'Specialization' column."}, status=400)

            # Add specializations to the database
            specializations = df['Specialization'].unique()
            for spec in specializations:
                Specialization.objects.get_or_create(specialization=spec, year=selected_year)

            return JsonResponse({"success": "CSV data has been successfully uploaded."})
        except Exception as e:
            return JsonResponse({"error": f"Error processing file: {e}"}, status=500)

    # Render the upload form
    return render(request, 'upload_csv.html', {'YEAR_CHOICES': YEAR_CHOICES})

def upload_data(request):
    if request.method == 'POST':
        upload_type = request.POST.get('upload_type')
        form = CSVUploadForm(request.POST, request.FILES)

        if form.is_valid():
            try:
                csv_file = request.FILES['csv_file']
                data = pd.read_csv(csv_file)

                # Mapping semester upload_type to the corresponding model
                semester_models = {
                    'semester_1': Semester1,
                    'semester_2': Semester2,
                    'semester_3': Semester3,
                    'semester_4': Semester4,
                    'semester_5': Semester5,
                    'semester_6': Semester6,
                    'semester_7': Semester7,
                    'semester_8': Semester8,
                }

                # Handle different upload types
                if upload_type == 'student_data':
                    # Process Student Data
                    for _, row in data.iterrows():
                        university_id = row.get('Universirty ID')
                        if pd.isna(university_id):
                            continue  # Skip rows with missing University ID

                        Student.objects.update_or_create(
                            student_id=university_id,
                            defaults={
                                'full_name': row.get('Full name', ''),
                                'regulation': row.get('Regulation', ''),
                                'counselor_name': row.get('Name of Counsellor', ''),
                                'crt_status': row.get('CRT', ''),
                                'hobbies_and_interests': row.get('Hobbies & Interests', ''),
                                'contact': row.get('Contact (student)', ''),
                                'Specialization': row.get('Specialization', ''),
                                'Hostler': row.get('Hostler', ''),
                            }
                        )

                elif upload_type == 'sil_points':
                    # Process SIL Points Data
                    for _, row in data.iterrows():
                        university_id = row.get('Universirty ID')
                        if pd.isna(university_id):
                            continue  # Skip rows with missing University ID

                        student = get_object_or_404(Student, student_id=university_id)

                        SILPoints.objects.update_or_create(
                            student=student,
                            defaults={
                                'tech': row.get('Tech', 0),
                                'lch': row.get('LCH', 0),
                                'hwb': row.get('HWB', 0),
                                'eso': row.get('ESO', 0),
                                'iie': row.get('IIE', 0)
                            }
                        )

                elif upload_type.startswith('semester_'):
                    # Get the appropriate model based on the upload_type
                    semester_model = semester_models.get(upload_type)
                    if semester_model:
                        # Get the ContentType for the selected semester model
                        semester_content_type = ContentType.objects.get_for_model(semester_model)

                        for _, row in data.iterrows():
                            university_id = row.get('Universirty ID')
                            if pd.isna(university_id):
                                continue  # Skip rows with missing University ID

                            student = get_object_or_404(Student, student_id=university_id)

                            # Create or update the semester data
                            semester_instance, _ = semester_model.objects.update_or_create(
                                student=student,
                                defaults={
                                    'sgpa': row.get(f'SGPA.{upload_type.split("_")[1]}', 0),
                                    'cgpa': row.get(f'CGPA.{upload_type.split("_")[1]}', 0)
                                }
                            )

                            # Update or create courses for the semester
                            for col in data.columns:
                                if f'-Sem.{upload_type.split("_")[1]}' in col:
                                    course_code = col.split('-')[0]
                                    course_name = row.get(f'{course_code}-Sem.{upload_type.split("_")[1]}', '')

                                    course_defaults = {
                                        'credits': row.get(f'{course_code}-Credits.{upload_type.split("_")[1]}', 0),
                                        'grade': row.get(f'{course_code}-Grade.{upload_type.split("_")[1]}', 'N/A'),
                                        'mode': row.get(f'{course_code}-Mode.{upload_type.split("_")[1]}', 'N/A'),
                                        'category': row.get(f'{course_code}-Category.{upload_type.split("_")[1]}', 'General'),
                                        'attendance': row.get(f'{course_code}-Attendance.{upload_type.split("_")[1]}', 0),
                                        'backlog': row.get(f'{course_code}-Backlog.{upload_type.split("_")[1]}', ''),
                                    }

                                    # Update or create the Course using course code as unique identifier
                                    Course.objects.update_or_create(
                                        semester_content_type=semester_content_type,
                                        semester_object_id=semester_instance.id,
                                        code=course_code,
                                        defaults={
                                            'course_name': course_name,
                                            **course_defaults,
                                        }
                                    )

                return JsonResponse({'success': True, 'message': 'File uploaded successfully.'})

            except Exception as e:
                # Log the error message for debugging
                print(f"Error processing file: {str(e)}")
                return JsonResponse({'success': False, 'message': f'Error processing file: {str(e)}'})

        else:
            return JsonResponse({'success': False, 'message': 'Invalid form data.'})

    else:
        form = CSVUploadForm()

    return render(request, 'upload.html', {'form': form})




def student_dashboard(request, student_id):
    # Retrieve the student data
    student = get_object_or_404(Student, student_id=student_id)

    # Retrieve SIL points for the student
    sil_points = SILPoints.objects.filter(student=student).first()
    if sil_points:
        sil_points_total = sil_points.tech + sil_points.lch + sil_points.hwb + sil_points.eso + sil_points.iie
    else:
        sil_points_total = "No data found"

    # Retrieve semesters data for the student from different semester models
    semesters = {
        'Semester 1': Semester1.objects.filter(student=student).first(),
        'Semester 2': Semester2.objects.filter(student=student).first(),
        'Semester 3': Semester3.objects.filter(student=student).first(),
        'Semester 4': Semester4.objects.filter(student=student).first(),
        'Semester 5': Semester5.objects.filter(student=student).first(),
        'Semester 6': Semester6.objects.filter(student=student).first(),
        'Semester 7': Semester7.objects.filter(student=student).first(),
        'Semester 8': Semester8.objects.filter(student=student).first(),
    }

    # Create a list of tuples (semester_name, semester, courses)
    semester_data = [
        (
            semester_name,
            semester,
            Course.objects.filter(
                semester_object_id=semester.id,
                semester_content_type__model=semester.__class__.__name__.lower()
            ) if semester else []
        )
        for semester_name, semester in semesters.items()
    ]

    # Prepare data for the frontend
    frontend_data = []

    for semester_name, semester, courses in semester_data:
        promoted_courses = 0
        condoned_courses = 0
        detained_courses = 0

        for course in courses:
            if hasattr(course, 'attendance'):
                if course.attendance >= 85:
                    promoted_courses += 1
                elif 70 <= course.attendance < 85:
                    condoned_courses += 1
                elif course.attendance < 70:
                    detained_courses += 1

        # Append data for the current semester
        frontend_data.append({
            "semester_name": semester_name,
            'semester' : semester,
            "promoted_courses": promoted_courses,
            "condoned_courses": condoned_courses,
            "detained_courses": detained_courses,
            "courses": courses,
        })

    # Render the dashboard template with the student data
    return render(request, 'dashboard.html', {
        'student': student,
        'sil_points': sil_points,
        'sil_points_total': sil_points_total,
        'frontend_data': frontend_data,
        'semester_data' : semester_data
    })



def dashboard(request):
    # Get the selected year from the dropdown (default to Y23)
    selected_year = request.GET.get('year', 'Y23').upper()
    selected_years = selected_year.lower()
    # Filter students based on the selected year
    year_prefix = f"{selected_year[-2:]}"  # Extract last two digits
    students = Student.objects.filter(student_id__startswith=year_prefix)

    # Data for the charts
    regulations = students.values_list('regulation', flat=True)
    regulation_counts = dict(Counter(regulations))

    crt_status_counts = {
        "CRT": students.filter(crt_status="Yes").count(),
        "Non-CRT": students.filter(crt_status="No").count(),
    }

    hostler_counts = {
        "Hostler": students.filter(Hostler="Yes").count(),
        "Day Scholar": students.filter(Hostler="No").count(),
    }

    # Filter specializations for the selected year
    specializations = Specialization.objects.filter(year=selected_years)

    # Count students in each specialization
    specialization_counts = [
        {
            'specialization': spec.specialization,
            'count': students.filter(Specialization=spec.specialization).count(),
            'year': spec.year,
        }
        for spec in specializations
    ]

    context = {
        'students': students,
        'selected_year': selected_year,
        'regulation_counts': regulation_counts,
        'crt_status_counts': crt_status_counts,
        'hostler_counts': hostler_counts,
        'specialization_counts': specialization_counts,
    }
    return render(request, 'student_list.html', context)


# def edit_student(request, student_id):
#     student = get_object_or_404(Student, student_id=student_id)
#     sil_points = SILPoints.objects.filter(student=student).first()
#     semesters = {
#         'Semester 1': Semester1.objects.filter(student=student).first(),
#         'Semester 2': Semester2.objects.filter(student=student).first(),
#         # Add other semesters similarly
#     }
#     course_options = CourseOptions.objects.all()  # Fetch all course options for the form
#
#     if request.method == 'POST':
#         # Update student data
#         student.full_name = request.POST.get('full_name', student.full_name)
#         student.contact = request.POST.get('contact', student.contact)
#         student.regulation = request.POST.get('regulation', student.regulation)
#         student.counselor_name = request.POST.get('counselor_name', student.counselor_name)
#         student.crt_status = request.POST.get('crt_status', student.crt_status)
#         student.hobbies_and_interests = request.POST.get('hobbies_and_interests', student.hobbies_and_interests)
#         student.save()
#
#         # Update or create SIL points
#         if not sil_points:
#             sil_points = SILPoints(student=student)
#         sil_points.tech = request.POST.get('tech', sil_points.tech)
#         sil_points.lch = request.POST.get('lch', sil_points.lch)
#         sil_points.hwb = request.POST.get('hwb', sil_points.hwb)
#         sil_points.eso = request.POST.get('eso', sil_points.eso)
#         sil_points.iie = request.POST.get('iie', sil_points.iie)
#         sil_points.save()
#
#         # Update semesters and courses
#         for semester_name, semester in semesters.items():
#             if semester:
#                 semester.sgpa = request.POST.get(f'sgpa_{semester_name.lower()}', semester.sgpa)
#                 semester.cgpa = request.POST.get(f'cgpa_{semester_name.lower()}', semester.cgpa)
#                 semester.save()
#
#                 # Update or create courses for the semester
#                 for course_option in course_options:
#                     # If the course is checked, update or create it
#                     if request.POST.get(f'{course_option.course_name}_checked_{semester_name.lower()}'):
#                         course, created = Course.objects.update_or_create(
#                             semester_content_type=ContentType.objects.get_for_model(semester),
#                             semester_object_id=semester.id,
#                             course_name=course_option.course_name,
#                             defaults={
#                                 'credits': course_option.credits,
#                                 'mode': course_option.mode,
#                                 'code': course_option.code,
#                                 'category': course_option.category,
#                                 'grade': request.POST.get(f'{course_option.course_name}_grade_{semester_name.lower()}', 'N/A'),
#                                 'attendance': request.POST.get(f'{course_option.course_name}_attendance_{semester_name.lower()}', 0),
#                                 'backlog': request.POST.get(f'{course_option.course_name}_backlog_{semester_name.lower()}', 0),
#                             }
#                         )
#
#         return redirect('students:student_dashboard', student_id=student.student_id)
#
#     # Prepare data for the template
#     semester_data = [
#         (semester_name, semester, Course.objects.filter(semester_object_id=semester.id, semester_content_type__model=semester.__class__.__name__.lower()) if semester else [])
#         for semester_name, semester in semesters.items()
#     ]
#
#     return render(request, 'edit_student.html', {
#         'student': student,
#         'sil_points': sil_points,
#         'semester_data': semester_data,
#         'course_options': course_options,
#     })




# View to handle file upload
# View to handle file upload
@csrf_exempt
def upload_attendance(request):
    if request.method == 'POST' and request.FILES['file']:
        csv_file = request.FILES['file']

        # Check if it's a valid CSV file
        if not csv_file.name.endswith('.csv'):
            return JsonResponse({'error': 'This is not a CSV file.'})

        file_data = csv_file.read().decode('utf-8').splitlines()
        csv_reader = csv.DictReader(file_data)

        total_rows = len(list(csv_reader))
        csv_file.seek(0)  # Reset file pointer for re-reading
        csv_reader = csv.DictReader(file_data)
        processed_rows = 0

        successful_submissions = []
        failed_submissions = []

        # Process CSV data
        for row in csv_reader:
            try:
                student_id = row['student_uni_id'].strip()
                course_code = row['coursecode'].strip()
                attendance = float(row['percentage'].replace('%', '').strip())

                # Get the student
                student = Student.objects.get(student_id=student_id)

                # Find the correct semester model dynamically
                semester_model = None
                for i in range(1, 9):  # Semester1 to Semester8
                    model_name = f"Semester{i}"
                    semester_model = globals().get(model_name)

                    if semester_model and semester_model.objects.filter(student=student).exists():
                        break

                if semester_model is None:
                    print(f"Semester model not found for student {student_id}")
                    failed_submissions.append({
                        'student_id': student_id,
                        'course_code': course_code,
                        'error': 'Semester not found'
                    })
                    continue

                semester_instance = semester_model.objects.get(student=student)

                # Get the ContentType for the found semester model
                content_type = ContentType.objects.get_for_model(semester_model)

                # Get all courses for this student and course code across semesters
                courses = Course.objects.filter(semester_content_type=content_type,
                                                semester_object_id=semester_instance.id,
                                                code=course_code)

                if courses.exists():
                    # Update attendance for matching course(s)
                    for course in courses:
                        course.attendance = attendance
                        course.save()

                    successful_submissions.append({
                        'student_id': student_id,
                        'course_code': course_code,
                        'course_name': courses.first().course_name,
                        'attendance': attendance,
                        'status': 'Success'
                    })
                else:
                    print(f"Course {course_code} not found for student {student_id} in {semester_model}")
                    failed_submissions.append({
                        'student_id': student_id,
                        'course_code': course_code,
                        'error': f"Course {course_code} not found"
                    })

                processed_rows += 1

            except Exception as e:
                print(f"Error processing row {row}: {e}")
                failed_submissions.append({
                    'student_id': student_id,
                    'course_code': course_code,
                    'error': str(e)
                })
                continue

        return JsonResponse({
            'success': True,
            'processed_rows': processed_rows,
            'total_rows': total_rows,
            'successful_submissions': successful_submissions,
            'failed_submissions': failed_submissions
        })

    return render(request, 'upload_attendance.html')

def specialization_students(request, specialization, year):
    year_prefix = f"{year[-2:]}"
    students = Student.objects.filter(
        Specialization=specialization,  # Corrected the field name to match the `Student` model
        student_id__startswith=year_prefix
    )
    return render(request, 'specialization_students.html', {'students': students, 'specialization': specialization, 'year': year})

def download_specialization_csv(request, specialization, year):
    year_prefix = f"{year[-2:]}"
    students = Student.objects.filter(
        Specialization=specialization,
        student_id__startswith=year_prefix
    )

    # Create the HTTP response with CSV header
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{specialization}_{year}_students.csv"'

    # Create CSV writer
    writer = csv.writer(response)

    # Write header row
    writer.writerow(['Student ID', 'Full Name', 'Specialization', 'CRT Status', 'Hostler', 'Regulation'])

    # Write data rows
    for student in students:
        writer.writerow([
            student.student_id,
            student.full_name,
            specialization,
            student.crt_status,
            student.Hostler,
            student.regulation,
        ])

    return response


from openpyxl import Workbook
from openpyxl.styles import PatternFill

def download_template(request):
    if request.method == 'POST':
        year = request.POST.get('year')
        semester = request.POST.get('semester')
        uploaded_file = request.FILES.get('course_csv')

        if not year or not semester:
            return JsonResponse({'success': False, 'message': 'Year and semester are required.'})   

        if not uploaded_file:
            return JsonResponse({'success': False, 'message': 'Course CSV file is required.'})

        try:
            # Read the uploaded CSV file
            course_data = pd.read_csv(uploaded_file)

            # Validate the necessary columns
            required_columns = ['Course Name', 'Course Code']
            if not all(col in course_data.columns for col in required_columns):
                return JsonResponse({'success': False, 'message': 'CSV file must contain "Course Name" and "Course Code" columns.'})

            # Generate template
            workbook = Workbook()
            sheet = workbook.active
            sheet.title = f"Semester_{semester}_Template"

            # Define colors for each column type
            column_colors = {
                'Sem': 'FFB6C1',
                'Credits': 'ADD8E6',
                'Grade': '90EE90',
                'Mode': 'FFFFE0',
                'Category': 'DDA0DD',
                'Attendance': 'FFA07A',
                'Backlog': '778899'
            }

            # Add dynamic headers
            headers = ['University ID', f'SGPA.{semester}', f'CGPA.{semester}']
            course_mappings = {}
            for _, row in course_data.iterrows():
                course_code = row['Course Code']
                course_name = row['Course Name']
                headers.extend([
                    f'{course_code}-Sem.{semester}',
                    f'{course_code}-Credits.{semester}',
                    f'{course_code}-Grade.{semester}',
                    f'{course_code}-Mode.{semester}',
                    f'{course_code}-Category.{semester}',
                    f'{course_code}-Attendance.{semester}',
                    f'{course_code}-Backlog.{semester}'
                ])
                course_mappings[f'{course_code}-Sem.{semester}'] = course_name  # Map the course name to the header

            sheet.append(headers)

            # Apply colors to headers
            sem_column_i = []
            for col_index, header in enumerate(headers, start=1):
                for key, color in column_colors.items():
                    if key in header:
                        cell = sheet.cell(row=1, column=col_index)
                        cell.fill = PatternFill(start_color=color, end_color=color, fill_type="solid")
                        if '-Sem.' in header:
                            sem_column_i.append(col_index)
                        break

            # Pre-populate IDs based on the selected year
            student_ids = Student.objects.filter(student_id__startswith=year).values_list('student_id', flat=True)
            for student_id in student_ids:
                row_data = [student_id, '', '']  # University ID, SGPA, CGPA
                for header in headers[3:]:  # Skip first 3 columns (University ID, SGPA, CGPA)
                    if header in course_mappings:
                        row_data.append(course_mappings[header])  # Fill with course name
                    else:
                        row_data.append('')  # Fill empty for other columns
                sheet.append(row_data)

                # Apply colors to the entire 'Sem' column
            for  sem_column_index in sem_column_i :
                sem_color = column_colors['Sem']
                for row in sheet.iter_rows(min_row=1, max_row=sheet.max_row, min_col=sem_column_index,
                                           max_col=sem_column_index):
                        for cell in row:
                            cell.fill = PatternFill(start_color=sem_color, end_color=sem_color, fill_type="solid")

        # Create response
            response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            response['Content-Disposition'] = f'attachment; filename=Semester_{semester}_Template.xlsx'
            workbook.save(response)
            return response

        except Exception as e:
            return JsonResponse({'success': False, 'message': f'Error processing file: {str(e)}'})

    # Render the page with form
    return render(request, 'download_template.html', {'semesters': range(1, 9)})



def download_csv_templates(request, file_number):
    # Define the file mapping based on integer input
    file_mapping = {
        5: 'Semister_cources.csv',
        1: 'students_data.csv',
        2: 'sil.csv',
        3: 'Specialization.csv',
        4: 'upload_attendence.csv',
    }

    # Get the file name based on the input integer
    file_name = file_mapping.get(file_number)

    if not file_name:
        raise Http404("Invalid file number")


    file_path = os.path.join(settings.STATICFILES_DIRS[0], 'csv_Templates', file_name)

    if not os.path.exists(file_path):
        raise Http404("File not found")

    # Read and serve the file
    with open(file_path, 'rb') as file:
        response = HttpResponse(file, content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{file_name}"'
        return response

def unique_courses_view(request, batch):
    # Extract the numeric part from the prefix (e.g., "y22" -> "22")
    numeric_id = batch[1:]  # Get everything except the first character

    # Filter students by the numeric ID prefix
    students = Student.objects.filter(student_id__contains=numeric_id)

    # Get the content types for all Semester models
    semester_content_types = ContentType.objects.filter(
        model__in=[
            "semester1", "semester2", "semester3", "semester4",
            "semester5", "semester6", "semester7", "semester8"
        ]
    )

    # Prepare a list to collect courses and student count
    course_counts = {}

    # Iterate over semester content types
    for content_type in semester_content_types:
        semester_model = content_type.model_class()

        # Filter semesters related to the students
        semesters = semester_model.objects.filter(student__in=students)

        # Get courses related to these semesters
        courses = Course.objects.filter(
            semester_content_type=content_type,
            semester_object_id__in=semesters.values_list('id', flat=True)
        )

        # Count unique students per course
        for course in courses:
            if course.code not in course_counts:
                course_counts[course.code] = {
                    'course_name': course.course_name,
                    'student_count': 0
                }

            # Count students for this specific course
            enrolled_students = semesters.filter(
                id=course.semester_object_id
            ).values_list('student_id', flat=True).distinct()

            course_counts[course.code]['student_count'] += len(enrolled_students)

    # Prepare the data to be passed to the template
    courses_data = [
        {
            'code': code,
            'course_name': data['course_name'],
            'student_count': data['student_count']

        }
        for code, data in course_counts.items()
    ]

    # Render the data in the template
    return render(request, 'unique_courses.html', {'courses': courses_data, 'year': batch})


from django.shortcuts import render
from django.db.models import Q
from .models import Student, Course, Semester1, Semester2, Semester3, Semester4, Semester5, Semester6, Semester7, Semester8
from django.contrib.contenttypes.models import ContentType


def students_in_course_view(request, course_code, batch):
    # Extract the numeric part from the batch (e.g., "y22" -> "22")
    numeric_id = batch[1:]

    # Get the course object based on the course_code
    course = Course.objects.filter(code=course_code).first()

    if not course:
        # Return an error message if the course is not found
        return render(request, 'error.html', {'message': 'Course not found'})

    # Filter students by the batch number (numeric part of student_id)
    students = Student.objects.filter(student_id__contains=numeric_id)

    # Initialize an empty list to store student data
    enrolled_students = []

    # List of semester models
    semester_models = [Semester1, Semester2, Semester3, Semester4, Semester5, Semester6, Semester7, Semester8]

    # Iterate over each semester model and check if students are enrolled in the course
    for semester_number, semester_model in enumerate(semester_models, start=1):
        # Get the ContentType for the semester model
        semester_content_type = ContentType.objects.get_for_model(semester_model)

        # Filter courses related to this semester model and course code
        semester_courses = Course.objects.filter(
            semester_content_type=semester_content_type,
            code=course_code  # Only include the course with the matching code
        )

        # Check for each student if they are enrolled in the course in this semester
        for semester_instance in semester_model.objects.filter(student__in=students):
            # Add students enrolled in this course
            for semester_course in semester_courses:
                if semester_course.semester == semester_instance:
                    enrolled_students.append({
                        'student': semester_instance.student,
                        'course': semester_course,
                        'grade': semester_course.grade,
                        'backlog': semester_course.backlog,
                        'semester': semester_number  # Add semester number to the data
                    })

    # Render the student data in the template
    return render(request, 'students_in_course.html', {'students': enrolled_students, 'course': course, 'year': batch})

