from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('batch/<int:batch_id>/', views.batch_detail, name='batch_detail'),
    path('lecture/add/', views.add_lecture, name='add_lecture'),
    path('assignment/add/', views.add_assignment, name='add_assignment'),
    path('batch/<int:batch_id>/tracker/', views.assignment_tracker, name='assignment_tracker'),
    path('submission/<int:submission_id>/update/', views.update_submission, name='update_submission'),
    path('student/<int:student_id>/report/', views.student_report, name='student_report'),
]
