from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Problem, TestCase, Solution

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'full_name', 'get_problems_solved_count', 'get_accuracy', 'date_joined']
    search_fields = ['username', 'email', 'full_name']
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('full_name', 'date_of_birth')}),
    )

@admin.register(Problem)
class ProblemAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'difficulty', 'get_acceptance_rate', 'created_at']
    list_filter = ['difficulty', 'created_at']
    search_fields = ['code', 'name']

@admin.register(TestCase)
class TestCaseAdmin(admin.ModelAdmin):
    list_display = ['problem', 'is_sample', 'created_at']
    list_filter = ['is_sample', 'problem']

@admin.register(Solution)
class SolutionAdmin(admin.ModelAdmin):
    list_display = ['user', 'problem', 'language', 'verdict', 'runtime', 'submitted_at']
    list_filter = ['verdict', 'language', 'submitted_at']