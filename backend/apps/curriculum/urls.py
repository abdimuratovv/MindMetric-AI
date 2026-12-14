from django.urls import path

from . import views

urlpatterns = [
    path('', views.CurriculumView.as_view(), name='curriculum'),
    path('files/<slug:key>/', views.CurriculumFileView.as_view(), name='curriculum-file'),
    path('topics/', views.TopicCreateView.as_view(), name='curriculum-topics'),
    path('topics/<int:pk>/', views.TopicView.as_view(), name='curriculum-topic'),
    path('independent/', views.StudentTopicsView.as_view(), name='curriculum-independent'),
]
