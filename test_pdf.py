#!/usr/bin/env python
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'school_grades.settings')
django.setup()

from grades.models import Student, Subject, Grade
from grades.views import generate_student_pdf
from django.test import RequestFactory
from django.contrib.auth.models import User

def test_pdf_generation():
    try:
        # Check if we have any students
        students = Student.objects.all()
        if not students.exists():
            print("No students found in database. Creating a test student...")

            # Create a test user
            user, created = User.objects.get_or_create(
                username='testuser',
                defaults={'email': 'test@example.com'}
            )

            # Create a test student
            student = Student.objects.create(
                user=user,
                first_name='John',
                last_name='Doe',
                student_id='TEST001',
                form=1
            )

            # Create some subjects
            subjects_data = [
                ('English', 85),
                ('Mathematics', 78),
                ('Science', 82),
                ('Social Studies', 75),
                (' Chichewa', 88),
                ('Religious Education', 80),
            ]

            for subject_name, score in subjects_data:
                subject, _ = Subject.objects.get_or_create(name=subject_name)
                Grade.objects.create(
                    student=student,
                    subject=subject,
                    score=score,
                    term='Term 1'
                )

            print(f"Created test student: {student.first_name} {student.last_name}")
            students = [student]

        # Test PDF generation for first student
        student = students.first()
        print(f"Testing PDF generation for student: {student.first_name} {student.last_name}")

        # Create a mock request
        factory = RequestFactory()
        request = factory.get('/')

        # Generate PDF
        response = generate_student_pdf(student, 'T1', request)

        if response.status_code == 200:
            print("✅ PDF generation successful!")
            print(f"Content type: {response.get('Content-Type')}")
            print(f"Content length: {len(response.content)} bytes")
            return True
        else:
            print(f"❌ PDF generation failed with status: {response.status_code}")
            return False

    except Exception as e:
        print(f"❌ Error during PDF generation test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    success = test_pdf_generation()
    sys.exit(0 if success else 1)