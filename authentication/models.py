from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('student', 'Student'),
        ('user', 'User'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')

    def __str__(self):
        return self.username

class ReadingMaterial(models.Model):
    title = models.CharField(max_length=255)
    content = models.TextField()
    language = models.CharField(max_length=10, default='en')
    course = models.CharField(max_length=100, blank=True)
    grade_level = models.CharField(max_length=50, blank=True)
    uploaded_by = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='uploaded_materials')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class ReadingAttempt(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='reading_attempts')
    material = models.ForeignKey(ReadingMaterial, on_delete=models.CASCADE, related_name='attempts')
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    score = models.FloatField(default=0.0)

    def __str__(self):
        return f"{self.user.username} - {self.material.title}"

class PerformanceMetrics(models.Model):
    attempt = models.OneToOneField(ReadingAttempt, on_delete=models.CASCADE, related_name='metrics')
    transcribed_text = models.TextField(blank=True)
    accuracy_score = models.FloatField(default=0.0)
    reading_rate = models.FloatField(default=0.0)
    reading_level = models.CharField(max_length=20, default='Beginner')
    mispronunciations = models.IntegerField(default=0)
    skipped_words = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.attempt.student.username} - {self.attempt.material.title} - {self.reading_rate} WPM"
