from rest_framework import serializers
from .models import InterviewSession, InterviewQuestion, CandidateResponse, SessionFeedback
from users.models import CustomUser


class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'email', 'first_name', 'last_name']


class InterviewQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewQuestion
        fields = '__all__'


class CandidateResponseSerializer(serializers.ModelSerializer):
    class Meta:
        model = CandidateResponse
        fields = '__all__'


class InterviewSessionSerializer(serializers.ModelSerializer):
    user = CustomUserSerializer(read_only=True)
    questions = InterviewQuestionSerializer(many=True, read_only=True)
    responses = CandidateResponseSerializer(many=True, read_only=True)
    feedback = serializers.SerializerMethodField()

    class Meta:
        model = InterviewSession
        fields = '__all__'

    def get_feedback(self, obj):
        if hasattr(obj, 'feedback'):
            return SessionFeedbackSerializer(obj.feedback).data
        return None


class SessionFeedbackSerializer(serializers.ModelSerializer):
    class Meta:
        model = SessionFeedback
        fields = '__all__'


class CreateInterviewSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewSession
        fields = ['job_position']  # user auto-filled from request.user
