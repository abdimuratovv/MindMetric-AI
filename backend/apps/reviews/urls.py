from django.urls import path

from . import views

urlpatterns = [
    path('students/', views.TeacherStudentListView.as_view(), name='teacher-students'),
    path('students/bulk-approve/', views.BulkApproveReviewsView.as_view(), name='teacher-bulk-approve'),
    path('students/<int:student_id>/', views.TeacherStudentDetailView.as_view(), name='teacher-student-detail'),
    path('students/<int:student_id>/review/', views.SubmitReviewView.as_view(), name='teacher-submit-review'),
    path('students/<int:student_id>/essays/', views.TeacherEssayListView.as_view(), name='teacher-essays'),
    path(
        'students/<int:student_id>/essays/<int:response_id>/',
        views.TeacherEssayReviewView.as_view(), name='teacher-essay-review',
    ),
]
