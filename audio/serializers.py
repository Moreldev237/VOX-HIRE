from rest_framework import serializers
from .models import AudioChunk  # Will define in models


class AudioChunkSerializer(serializers.ModelSerializer):
    class Meta:
        model = AudioChunk
        fields = '__all__'

class VADResultSerializer(serializers.Serializer):
    has_speech = serializers.BooleanField()
    duration = serializers.FloatField()
