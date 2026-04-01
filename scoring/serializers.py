from rest_framework import serializers
from .models import ScoreMetric


class ScoreMetricSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScoreMetric
        fields = '__all__'

