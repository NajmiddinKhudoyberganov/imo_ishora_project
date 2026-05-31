from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Category, Word


@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    list_display = ['id', 'name', 'description']
    search_fields = ['name']


@admin.register(Word)
class WordAdmin(ModelAdmin):
    list_display = ['id', 'word_text', 'category']
    list_filter = ['category']
    search_fields = ['word_text']
    fields = ['category', 'word_text', 'sign_video']