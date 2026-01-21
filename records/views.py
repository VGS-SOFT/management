from django.shortcuts import render, get_object_or_404, redirect
from .models import Batch, Lecture, Assignment, Student, Submission
from .forms import LectureForm, AssignmentForm, SubmissionForm

from django.db.models import Count

def dashboard(request):
    """Displays the main dashboard with a list of batches and recent lectures."""
    batches = Batch.objects.annotate(student_count=Count('students')).all()
    recent_lectures = Lecture.objects.select_related('batch').order_by('-date', '-time')[:5]
    return render(request, 'records/dashboard.html', {
        'batches': batches,
        'recent_lectures': recent_lectures
    })

def batch_detail(request, batch_id):
    """Shows the details of a specific batch, including students and lectures."""
    batch = get_object_or_404(Batch, pk=batch_id)
    return render(request, 'records/batch_detail.html', {'batch': batch})

def add_lecture(request):
    """Handles the creation of a new lecture via a form."""
    if request.method == 'POST':
        form = LectureForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = LectureForm()
    return render(request, 'records/lecture_form.html', {'form': form})

def add_assignment(request):
    """Handles the creation of a new assignment via a form."""
    if request.method == 'POST':
        form = AssignmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = AssignmentForm()
    return render(request, 'records/assignment_form.html', {'form': form})

from django.db.models import Prefetch

def assignment_tracker(request, batch_id):
    """Displays a grid of students and their submission statuses for each assignment in a batch."""
    batch = get_object_or_404(Batch, pk=batch_id)
    
    # Prefetch submissions and related data
    students_with_submissions = Student.objects.filter(batch=batch).prefetch_related(
        Prefetch('submissions', queryset=Submission.objects.select_related('assignment'))
    )

    assignments = batch.assignments.all().order_by('due_date')

    # Create a structured dictionary for easy template rendering
    tracker_data = {}
    for student in students_with_submissions:
        # Create a map of assignment_id -> submission for the student
        student_submissions = {sub.assignment.id: sub for sub in student.submissions.all()}

        # Ensure a submission entry exists for every assignment (even if blank)
        submissions_list = []
        for assignment in assignments:
            submission = student_submissions.get(assignment.id)
            if not submission:
                # This handles cases where a student was added after an assignment was created
                submission, _ = Submission.objects.get_or_create(student=student, assignment=assignment)
            submissions_list.append(submission)
        
        tracker_data[student] = submissions_list

    return render(request, 'records/assignment_tracker.html', {
        'batch': batch,
        'assignments': assignments,
        'tracker_data': tracker_data
    })

def update_submission(request, submission_id):
    """Updates the status, grade, and feedback for a specific submission."""
    submission = get_object_or_404(Submission, pk=submission_id)
    if request.method == 'POST':
        form = SubmissionForm(request.POST, instance=submission)
        if form.is_valid():
            form.save()
            return redirect('assignment_tracker', batch_id=submission.student.batch.id)
    else:
        form = SubmissionForm(instance=submission)
    return render(request, 'records/submission_form.html', {'form': form, 'submission': submission})

def student_report(request, student_id):
    """Generates a report for a single student, showing submissions and lecture attendance."""
    student = get_object_or_404(Student, pk=student_id)

    submissions = student.submissions.select_related('assignment').all()
    lectures = student.batch.lectures.all()
    
    # Calculate progress metrics
    total_assignments = student.batch.assignments.count()
    completed_submissions = submissions.filter(status='COMPLETED').count()
    completion_rate = (completed_submissions / total_assignments * 100) if total_assignments > 0 else 0

    # Grade calculation (simple average, assuming numerical grades)
    grades = []
    for sub in submissions:
        if sub.grade:
            try:
                grades.append(float(sub.grade))
            except (ValueError, TypeError):
                pass  # Ignore non-numeric grades
    average_grade = sum(grades) / len(grades) if grades else "N/A"

    # Attendance calculation
    total_lectures = lectures.count()
    # This is a placeholder; a real app would have an Attendance model
    attendance_rate = 100 # Assuming full attendance for now

    context = {
        'student': student,
        'submissions': submissions,
        'lectures': lectures,
        'completion_rate': completion_rate,
        'average_grade': average_grade,
        'attendance_rate': attendance_rate,
        'total_assignments': total_assignments,
        'completed_submissions': completed_submissions,
    }

    return render(request, 'records/student_report.html', context)
