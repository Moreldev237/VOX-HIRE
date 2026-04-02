from rest_framework import serializers
from .models import InterviewSession, InterviewQuestion, CandidateResponse, SessionFeedback


class InterviewQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewQuestion
        fields = '__all__'


class InterviewSessionSerializer(serializers.ModelSerializer):
    questions = InterviewQuestionSerializer(source='questions', many=True, read_only=True)
    
    class Meta:
        model = InterviewSession
        fields = '__all__'
        read_only_fields = ('user', 'status', 'start_time', 'end_time', 'final_score', 'created_at', 'updated_at')


class CreateInterviewSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewSession
        fields = ('job_position',)
        extra_kwargs = {'job_position': {'required': True}}


class CandidateResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = CandidateResponse
        fields = '__all__'
        extra_kwargs = {
            'question': {'write_only': True},
            'audio_file': {'required': False},
        }


class SessionFeedbackSerializer(serializers.ModelSerializer):
    session = InterviewSessionSerializer(read_only=True)
    
    class Meta:
        model = SessionFeedback
        fields = '__all__'
        read_only_fields = '__all__'
