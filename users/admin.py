from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin
from unfold.admin import ModelAdmin

admin.site.unregister(User)

@admin.register(User)
class CustomUserAdmin(ModelAdmin, UserAdmin):
    list_display = ['id', 'username', 'email', 'is_staff', 'is_active', 'date_joined']
    search_fields = ['username', 'email']
    list_filter = ['is_staff', 'is_active']