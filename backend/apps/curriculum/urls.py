from django.urls import path

from . import views

urlpatterns = [
    path('', views.CurriculumView.as_view(), name='curriculum'),
    path('files/<slug:key>/', views.CurriculumFileView.as_view(), name='curriculum-file'),
]
