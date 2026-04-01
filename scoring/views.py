from rest_framework import viewsets
from drf_spectacular.utils import extend_schema, OpenApiResponse
from .models import ScoreMetric
from .serializers import ScoreMetricSerializer


@extend_schema(
    summary="Gestion des métriques de scoring",
    description="CRUD complet pour les métriques de notation utilisées dans l'évaluation des entretiens (précision technique, clarté, etc.). Supporte list/create/retrieve/update/partial_update/destroy."
)
class ScoreMetricViewSet(viewsets.ModelViewSet):
    queryset = ScoreMetric.objects.all()
    serializer_class = ScoreMetricSerializer

