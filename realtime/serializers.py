from rest_framework import serializers
from .models import StreamSession


class StreamSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = StreamSession
        fields = '__all__'
