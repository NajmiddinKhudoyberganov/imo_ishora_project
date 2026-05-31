from django.urls import path
from . import views
from .api_views import (
    CategoryListAPIView,
    CategoryDetailAPIView,
    WordListAPIView,
    WordDetailAPIView,
)

urlpatterns = [
    path('', views.home, name='home'),
    path('categories/', views.category_list, name='category_list'),
    path('category/<int:category_id>/', views.word_list, name='word_list'),
    path('word/<int:word_id>/', views.word_detail, name='word_detail'),
    path('word/<int:word_id>/learn/', views.mark_learned, name='mark_learned'),
    path('profile/', views.profile, name='profile'),
    path('search/', views.search, name='search'),
    path('quiz/<int:category_id>/', views.quiz, name='quiz'),
    path('quiz/<int:category_id>/result/', views.quiz_result, name='quiz_result'),

    # API
    path('api/categories/', CategoryListAPIView.as_view(), name='api_categories'),
    path('api/categories/<int:pk>/', CategoryDetailAPIView.as_view(), name='api_category_detail'),
    path('api/words/', WordListAPIView.as_view(), name='api_words'),
    path('api/words/<int:pk>/', WordDetailAPIView.as_view(), name='api_word_detail'),
]