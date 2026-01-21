from django.shortcuts import render, get_object_or_404, redirect
from .models import Batch, Lecture, Assignment, Student, Submission
from .forms import LectureForm, AssignmentForm, SubmissionForm

def dashboard(request):
    batches = Batch.objects.all()
    recent_lectures = Lecture.objects.order_by('-date', '-time')[:5]
    return render(request, 'records/dashboard.html', {
        'batches': batches,
        'recent_lectures': recent_lectures
    })

def batch_detail(request, batch_id):
    batch = get_object_or_404(Batch, pk=batch_id)
    return render(request, 'records/batch_detail.html', {'batch': batch})

def add_lecture(request):
    if request.method == 'POST':
        form = LectureForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = LectureForm()
    return render(request, 'records/lecture_form.html', {'form': form})

def add_assignment(request):
    if request.method == 'POST':
        form = AssignmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = AssignmentForm()
    return render(request, 'records/assignment_form.html', {'form': form})

def assignment_tracker(request, batch_id):
    batch = get_object_or_404(Batch, pk=batch_id)
    students = batch.students.all()
    assignments = batch.assignments.all()
    
    # Ensure submissions exist for all combinations
    for student in students:
        for assignment in assignments:
            Submission.objects.get_or_create(student=student, assignment=assignment)
            
    # Structure data for the template: list of rows, where each row is (student, list_of_submissions)
    tracker_data = []
    for student in students:
        student_submissions = []
        for assignment in assignments:
            sub = Submission.objects.get(student=student, assignment=assignment)
            student_submissions.append(sub)
        tracker_data.append({
            'student': student,
            'submissions': student_submissions
        })
        
    return render(request, 'records/assignment_tracker.html', {
        'batch': batch,
        'assignments': assignments,
        'tracker_data': tracker_data
    })

def update_submission(request, submission_id):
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
    student = get_object_or_404(Student, pk=student_id)
    submissions = student.submissions.all()
    # Simple attendance calculation based on lectures (assuming all lectures are mandatory)
    # real attendance would probably need an Attendance model, but for now we list lectures
    lectures = student.batch.lectures.all()
    
    return render(request, 'records/student_report.html', {
        'student': student,
        'submissions': submissions,
        'lectures': lectures
    })
