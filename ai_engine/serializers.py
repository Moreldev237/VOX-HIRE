from rest_framework import serializers
from .models import Transcript, IntentResult


class TranscriptSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transcript
        fields = '__all__'


class IntentResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = IntentResult
        fields = '__all__'
