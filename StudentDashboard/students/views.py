# students/views.py
from django.contrib.contenttypes.models import ContentType
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .forms import CSVUploadForm
import pandas as pd
from .models import Student, SILPoints, Semester1, Semester2, Semester3, Semester4, Semester5, Semester6, Semester7, Semester8, Course, CourseOptions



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
                                'contact': row.get('Contact (student)', '')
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
                                    course_name = col.split('-')[0]
                                    course_defaults = {
                                        'credits': row.get(f'{course_name}-Credits.{upload_type.split("_")[1]}', 0),
                                        'grade': row.get(f'{course_name}-Grade.{upload_type.split("_")[1]}', 'N/A'),
                                        'mode': row.get(f'{course_name}-Mode.{upload_type.split("_")[1]}', 'N/A'),
                                        'code': row.get(f'{course_name}-Code.{upload_type.split("_")[1]}', ''),
                                        'category': row.get(f'{course_name}-Category.{upload_type.split("_")[1]}',
                                                            'General')
                                    }
                                    # Update or create the Course with a GenericForeignKey to the semester
                                    Course.objects.update_or_create(
                                        semester_content_type=semester_content_type,
                                        semester_object_id=semester_instance.id,
                                        course_name=course_name,
                                        defaults=course_defaults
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
        (semester_name, semester, Course.objects.filter(semester_object_id=semester.id, semester_content_type__model=semester.__class__.__name__.lower()) if semester else [])
        for semester_name, semester in semesters.items()
    ]

    # Render the dashboard template with the student data
    return render(request, 'dashboard.html', {
        'student': student,
        'sil_points': sil_points,
        'semester_data': semester_data,
    })

def student_list(request):
    # Get all students to display in the table
    students = Student.objects.all()
    return render(request, 'student_list.html', {'students': students})

def edit_student(request, student_id):
    student = get_object_or_404(Student, student_id=student_id)
    sil_points = SILPoints.objects.filter(student=student).first()
    semesters = {
        'Semester 1': Semester1.objects.filter(student=student).first(),
        'Semester 2': Semester2.objects.filter(student=student).first(),
        # Add other semesters similarly
    }
    course_options = CourseOptions.objects.all()  # Fetch all course options for the form

    if request.method == 'POST':
        # Update student data
        student.full_name = request.POST.get('full_name', student.full_name)
        student.contact = request.POST.get('contact', student.contact)
        student.regulation = request.POST.get('regulation', student.regulation)
        student.counselor_name = request.POST.get('counselor_name', student.counselor_name)
        student.crt_status = request.POST.get('crt_status', student.crt_status)
        student.hobbies_and_interests = request.POST.get('hobbies_and_interests', student.hobbies_and_interests)
        student.save()

        # Update or create SIL points
        if not sil_points:
            sil_points = SILPoints(student=student)
        sil_points.tech = request.POST.get('tech', sil_points.tech)
        sil_points.lch = request.POST.get('lch', sil_points.lch)
        sil_points.hwb = request.POST.get('hwb', sil_points.hwb)
        sil_points.eso = request.POST.get('eso', sil_points.eso)
        sil_points.iie = request.POST.get('iie', sil_points.iie)
        sil_points.save()

        # Update semesters and courses
        for semester_name, semester in semesters.items():
            if semester:
                semester.sgpa = request.POST.get(f'sgpa_{semester_name.lower()}', semester.sgpa)
                semester.cgpa = request.POST.get(f'cgpa_{semester_name.lower()}', semester.cgpa)
                semester.save()

                # Update or create courses for the semester
                for course_option in course_options:
                    # If the course is checked, update or create it
                    if request.POST.get(f'{course_option.course_name}_checked_{semester_name.lower()}'):
                        course, created = Course.objects.update_or_create(
                            semester_content_type=ContentType.objects.get_for_model(semester),
                            semester_object_id=semester.id,
                            course_name=course_option.course_name,
                            defaults={
                                'credits': course_option.credits,
                                'mode': course_option.mode,
                                'code': course_option.code,
                                'category': course_option.category,
                                'grade': request.POST.get(f'{course_option.course_name}_grade_{semester_name.lower()}', 'N/A'),
                                'attendance': request.POST.get(f'{course_option.course_name}_attendance_{semester_name.lower()}', 0),
                                'backlog': request.POST.get(f'{course_option.course_name}_backlog_{semester_name.lower()}', 0),
                            }
                        )

        return redirect('students:student_dashboard', student_id=student.student_id)

    # Prepare data for the template
    semester_data = [
        (semester_name, semester, Course.objects.filter(semester_object_id=semester.id, semester_content_type__model=semester.__class__.__name__.lower()) if semester else [])
        for semester_name, semester in semesters.items()
    ]

    return render(request, 'edit_student.html', {
        'student': student,
        'sil_points': sil_points,
        'semester_data': semester_data,
        'course_options': course_options,
    })