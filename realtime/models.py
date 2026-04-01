from django.db import models
from interviews.models import InterviewSession


class StreamSession(models.Model):
    session = models.OneToOneField(InterviewSession, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

