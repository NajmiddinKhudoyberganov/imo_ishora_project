from django.db import models
from django.contrib.auth.models import User


class Category(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


class Word(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='words')
    word_text = models.CharField(max_length=100)
    sign_video = models.FileField(upload_to='words/videos/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.word_text


class Progress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='progresses')
    word = models.ForeignKey(Word, on_delete=models.CASCADE, related_name='progresses')
    viewed = models.BooleanField(default=False)
    completed = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'word']

    def __str__(self):
        return f"{self.user.username} - {self.word.word_text}"


class TrainingVideo(models.Model):
    word = models.ForeignKey(Word, on_delete=models.CASCADE, related_name='training_videos')
    video = models.FileField(upload_to='training/videos/')
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.word.word_text} - #{self.pk}"