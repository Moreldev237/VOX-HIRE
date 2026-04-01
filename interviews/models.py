from django.db import models
from django.utils.translation import gettext_lazy as _
from users.models import CustomUser


class InterviewSession(models.Model):
    STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('active', _('Active')),
        ('completed', _('Completed')),
        ('cancelled', _('Cancelled')),
    ]
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='interview_sessions')
    job_position = models.CharField(_('Job Position'), max_length=200)
    status = models.CharField(_('Status'), max_length=20, choices=STATUS_CHOICES, default='pending')
    start_time = models.DateTimeField(_('Start Time'), null=True, blank=True)
    end_time = models.DateTimeField(_('End Time'), null=True, blank=True)
    final_score = models.FloatField(_('Final Score'), null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Interview Session')
        verbose_name_plural = _('Interview Sessions')

    def __str__(self):
        return f"{self.user.email} - {self.job_position} ({self.status})"


class InterviewQuestion(models.Model):
    CATEGORY_CHOICES = [
        ('technical', _('Technical')),
        ('behavioral', _('Behavioral')),
        ('situational', _('Situational')),
    ]

    session = models.ForeignKey(InterviewSession, on_delete=models.CASCADE, related_name='questions')
    order = models.PositiveIntegerField(_('Order'))
    text = models.TextField(_('Question Text'))
    category = models.CharField(_('Category'), max_length=20, choices=CATEGORY_CHOICES)
    expected_keywords = models.JSONField(_('Expected Keywords'), default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order']
        verbose_name = _('Interview Question')
        verbose_name_plural = _('Interview Questions')

    def __str__(self):
        return f"Q{self.order}: {self.text[:50]}..."


class CandidateResponse(models.Model):
    question = models.ForeignKey(InterviewQuestion, on_delete=models.CASCADE, related_name='responses')
    audio_file = models.FileField(_('Audio File'), upload_to='interviews/audio/', blank=True)
    transcript = models.TextField(_('Transcript'))
    intent_score = models.FloatField(_('Intent Score'), default=0.0)
    emotion_analysis = models.JSONField(_('Emotion Analysis'), default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Candidate Response')
        verbose_name_plural = _('Candidate Responses')

    def __str__(self):
        return f"Response to Q{self.question.order}"


class SessionFeedback(models.Model):
    session = models.OneToOneField(InterviewSession, on_delete=models.CASCADE, related_name='feedback')
    strengths = models.TextField(_('Strengths'))
    improvements = models.TextField(_('Areas for Improvement'))
    technical_score = models.FloatField(_('Technical Score'))
    communication_score = models.FloatField(_('Communication Score'))
    overall_score = models.FloatField(_('Overall Score'))
    recommendations = models.TextField(_('Recommendations'), blank=True)
    generated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Session Feedback')
        verbose_name_plural = _('Session Feedbacks')

    def __str__(self):
        return f"Feedback for {self.session}"
