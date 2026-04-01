from django.db import models
from interviews.models import InterviewSession, CandidateResponse
from audio.models import AudioChunk


class Transcript(models.Model):
    chunk = models.ForeignKey(AudioChunk, on_delete=models.CASCADE, related_name='transcripts')
    text = models.TextField()
    confidence = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

class IntentResult(models.Model):
    response = models.ForeignKey(CandidateResponse, on_delete=models.CASCADE, related_name='intents')
    intent = models.CharField(max_length=100)
    confidence = models.FloatField()
    emotion = models.JSONField(default=dict)
