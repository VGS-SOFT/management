from django.test import TestCase
from django.urls import reverse
from .models import Batch, Student, Lecture, Assignment, Submission
from .forms import LectureForm, AssignmentForm, SubmissionForm
import datetime
from django.db import utils

class RecordsModelsTestCase(TestCase):
    def setUp(self):
        self.batch = Batch.objects.create(name="Test Batch", start_date="2024-01-01", end_date="2024-12-31")
        self.student = Student.objects.create(batch=self.batch, name="Test Student", email="test@example.com", phone="1234567890")
        self.assignment = Assignment.objects.create(batch=self.batch, title="Test Assignment", description="Test Description", due_date="2024-01-10")

    def test_batch_str(self):
        self.assertEqual(str(self.batch), "Test Batch")

    def test_student_str(self):
        self.assertEqual(str(self.student), "Test Student")

    def test_lecture_str(self):
        lecture = Lecture.objects.create(batch=self.batch, topic="Test Topic", date="2024-01-05", time="10:00", duration=60)
        self.assertEqual(str(lecture), "Test Topic (2024-01-05)")

    def test_assignment_str(self):
        self.assertEqual(str(self.assignment), "Test Assignment")

    def test_submission_str(self):
        submission = Submission.objects.create(student=self.student, assignment=self.assignment)
        self.assertEqual(str(submission), "Test Student - Test Assignment")

    def test_submission_uniqueness(self):
        Submission.objects.create(student=self.student, assignment=self.assignment)
        with self.assertRaises(utils.IntegrityError):
            Submission.objects.create(student=self.student, assignment=self.assignment)

class RecordsViewsTestCase(TestCase):
    def setUp(self):
        self.batch = Batch.objects.create(name="Test Batch", start_date="2024-01-01", end_date="2024-12-31")
        self.student = Student.objects.create(batch=self.batch, name="Test Student", email="test@example.com", phone="1234567890")
        self.lecture = Lecture.objects.create(batch=self.batch, topic="Test Topic", date="2024-01-05", time="10:00", duration=60)
        self.assignment = Assignment.objects.create(batch=self.batch, title="Test Assignment", description="Test Description", due_date="2024-01-10")
        self.submission = Submission.objects.create(student=self.student, assignment=self.assignment)

    def test_dashboard_view(self):
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'records/dashboard.html')

    def test_batch_detail_view(self):
        response = self.client.get(reverse('batch_detail', args=[self.batch.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'records/batch_detail.html')

    def test_add_lecture_view(self):
        response = self.client.get(reverse('add_lecture'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'records/lecture_form.html')

        lecture_data = {
            'batch': self.batch.id,
            'topic': 'New Lecture',
            'date': '2024-01-06',
            'time': '11:00',
            'duration': 90
        }
        response = self.client.post(reverse('add_lecture'), lecture_data)
        self.assertEqual(response.status_code, 302) # Redirects on success
        self.assertTrue(Lecture.objects.filter(topic='New Lecture').exists())

    def test_add_assignment_view(self):
        response = self.client.get(reverse('add_assignment'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'records/assignment_form.html')

        assignment_data = {
            'batch': self.batch.id,
            'title': 'New Assignment',
            'description': 'New Description',
            'due_date': '2024-01-15'
        }
        response = self.client.post(reverse('add_assignment'), assignment_data)
        self.assertEqual(response.status_code, 302) # Redirects on success
        self.assertTrue(Assignment.objects.filter(title='New Assignment').exists())

    def test_assignment_tracker_view(self):
        response = self.client.get(reverse('assignment_tracker', args=[self.batch.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'records/assignment_tracker.html')

    def test_update_submission_view(self):
        response = self.client.get(reverse('update_submission', args=[self.submission.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'records/submission_form.html')

        submission_data = {
            'status': 'COMPLETED',
            'grade': 'A',
            'feedback': 'Good work'
        }
        response = self.client.post(reverse('update_submission', args=[self.submission.id]), submission_data)
        self.assertEqual(response.status_code, 302) # Redirects on success
        self.submission.refresh_from_db()
        self.assertEqual(self.submission.status, 'COMPLETED')

    def test_student_report_view(self):
        response = self.client.get(reverse('student_report', args=[self.student.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'records/student_report.html')

class RecordsFormsTestCase(TestCase):
    def setUp(self):
        self.batch = Batch.objects.create(name="Test Batch", start_date="2024-01-01", end_date="2024-12-31")

    def test_lecture_form_valid(self):
        form = LectureForm(data={
            'batch': self.batch.id,
            'topic': 'Valid Lecture',
            'date': '2024-01-07',
            'time': '12:00',
            'duration': 45
        })
        self.assertTrue(form.is_valid())

    def test_lecture_form_invalid(self):
        form = LectureForm(data={})
        self.assertFalse(form.is_valid())
        self.assertIn('batch', form.errors)
        self.assertIn('topic', form.errors)

    def test_assignment_form_valid(self):
        form = AssignmentForm(data={
            'batch': self.batch.id,
            'title': 'Valid Assignment',
            'description': 'Valid Description',
            'due_date': '2024-01-20'
        })
        self.assertTrue(form.is_valid())

    def test_submission_form_valid(self):
        form = SubmissionForm(data={
            'status': 'PENDING',
        })
        self.assertTrue(form.is_valid())
