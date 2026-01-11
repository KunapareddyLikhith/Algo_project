from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

# Custom User Model
class CustomUser(AbstractUser):
    """Extended user model with OJ-specific fields"""
    full_name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    date_of_birth = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return self.username
    
    def get_problems_solved_count(self):
        return self.problems_solved.count()
    
    def get_accuracy(self):
        total = self.submissions.count()
        if total == 0:
            return 0
        accepted = self.submissions.filter(verdict='AC').count()
        return round((accepted / total) * 100, 2)
    
    class Meta:
        db_table = 'users'


# Problem Model
class Problem(models.Model):
    """Stores coding problems"""
    DIFFICULTY_CHOICES = [
        ('EASY', 'Easy'),
        ('MEDIUM', 'Medium'),
        ('HARD', 'Hard'),
    ]
    
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=50, unique=True)
    statement = models.TextField()
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='EASY')
    time_limit = models.IntegerField(default=1000)  # milliseconds
    memory_limit = models.IntegerField(default=256)  # MB
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    solved_by = models.ManyToManyField(CustomUser, related_name='problems_solved', blank=True)
    
    def __str__(self):
        return f"{self.code} - {self.name}"
    
    def get_acceptance_rate(self):
        total = self.solutions.count()
        if total == 0:
            return 0
        accepted = self.solutions.filter(verdict='AC').count()
        return round((accepted / total) * 100, 2)
    
    class Meta:
        db_table = 'problems'
        ordering = ['-created_at']


# Test Cases Model
class TestCase(models.Model):
    """Stores input/output test cases for each problem"""
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE, related_name='test_cases')
    input_data = models.TextField()
    expected_output = models.TextField()
    is_sample = models.BooleanField(default=False)
    time_limit = models.IntegerField(default=1000)
    memory_limit = models.IntegerField(default=256)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        sample_text = " (Sample)" if self.is_sample else ""
        return f"TestCase for {self.problem.code}{sample_text}"
    
    class Meta:
        db_table = 'test_cases'
        ordering = ['id']


# Solution/Submission Model
class Solution(models.Model):
    """Stores user submissions"""
    VERDICT_CHOICES = [
        ('AC', 'Accepted'),
        ('WA', 'Wrong Answer'),
        ('TLE', 'Time Limit Exceeded'),
        ('MLE', 'Memory Limit Exceeded'),
        ('RE', 'Runtime Error'),
        ('CE', 'Compilation Error'),
        ('PENDING', 'Pending'),
    ]
    
    LANGUAGE_CHOICES = [
        ('PYTHON', 'Python 3'),
        ('CPP', 'C++17'),
        ('JAVA', 'Java 11'),
        ('JAVASCRIPT', 'JavaScript (Node.js)'),
    ]
    
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE, related_name='solutions')
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='submissions')
    code = models.TextField()
    language = models.CharField(max_length=20, choices=LANGUAGE_CHOICES)
    verdict = models.CharField(max_length=10, choices=VERDICT_CHOICES, default='PENDING')
    runtime = models.IntegerField(null=True, blank=True)
    memory_used = models.IntegerField(null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    
    test_cases_passed = models.IntegerField(default=0)
    total_test_cases = models.IntegerField(default=0)
    error_message = models.TextField(null=True, blank=True)
    execution_output = models.TextField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.problem.code} - {self.verdict}"
    
    class Meta:
        db_table = 'solutions'
        ordering = ['-submitted_at']