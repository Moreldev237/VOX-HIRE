from django.db import models
from interviews.models import InterviewSession


class AudioChunk(models.Model):
    session = models.ForeignKey(InterviewSession, on_delete=models.CASCADE, related_name='audio_chunks')
    audio_data = models.BinaryField()  # Raw bytes from WS
    sample_rate = models.IntegerField(default=16000)
    created_at = models.DateTimeField(auto_now_add=True)

class VADResult(models.Model):
    chunk = models.ForeignKey(AudioChunk, on_delete=models.CASCADE)
    has_speech = models.BooleanField()
    speech_duration = models.FloatField()
    confidence = models.FloatField()
