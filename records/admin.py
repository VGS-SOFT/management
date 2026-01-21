from django.contrib import admin
from .models import Batch, Student, Lecture, Assignment, Submission

@admin.register(Batch)
class BatchAdmin(admin.ModelAdmin):
    list_display = ('name', 'start_date', 'end_date')
    search_fields = ('name',)

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('name', 'batch', 'email', 'phone')
    list_filter = ('batch',)
    search_fields = ('name', 'email')

@admin.register(Lecture)
class LectureAdmin(admin.ModelAdmin):
    list_display = ('topic', 'batch', 'date', 'duration')
    list_filter = ('batch', 'date')

@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'batch', 'due_date')
    list_filter = ('batch',)

@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('student', 'assignment', 'status', 'grade')
    list_filter = ('status', 'assignment__batch')
    search_fields = ('student__name', 'assignment__title')
