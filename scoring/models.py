from django.db import models
from interviews.models import InterviewSession


class ScoreMetric(models.Model):
    session = models.ForeignKey(InterviewSession, on_delete=models.CASCADE)
    category = models.CharField(max_length=50)
    score = models.FloatField()
    feedback = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

