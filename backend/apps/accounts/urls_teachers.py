from django.urls import path

from . import views

urlpatterns = [
    path('', views.TeacherListCreateView.as_view(), name='admin-teachers'),
    path('<int:teacher_id>/', views.TeacherDetailView.as_view(), name='admin-teacher-detail'),
]
