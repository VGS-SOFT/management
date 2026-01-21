import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'class_record.settings')
django.setup()

from django.contrib.auth.models import User
from records.models import Batch, Student, Lecture, Assignment, Submission
from datetime import date, time

# Create Superuser
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin')
    print("Superuser 'admin' created with password 'admin'")

# Create Dummy Data
if not Batch.objects.exists():
    b1 = Batch.objects.create(name='Digital Marketing Batch A', start_date=date(2023, 1, 1), end_date=date(2023, 6, 30))
    
    s1 = Student.objects.create(batch=b1, name='Alice Smith', email='alice@example.com', phone='1234567890')
    s2 = Student.objects.create(batch=b1, name='Bob Jones', email='bob@example.com', phone='0987654321')
    
    Lecture.objects.create(batch=b1, topic='Intro to SEO', date=date.today(), time=time(10, 0), duration=60, summary='Basics of SEO')
    
    a1 = Assignment.objects.create(batch=b1, title='Keyword Research', description='Find 10 keywords', due_date=date.today())
    
    print("Dummy data created: Batch, Students, Lecture, Assignment")
