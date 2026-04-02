from rest_framework import serializers
from .models import StreamSession
from interviews.serializers import InterviewSessionSerializer

class StreamSessionSerializer(serializers.ModelSerializer):
    session = InterviewSessionSerializer(read_only=True)
    
    class Meta:
        model = StreamSession
        fields = '__all__'

