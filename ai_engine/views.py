from rest_framework import viewsets
from drf_spectacular.utils import extend_schema, OpenApiResponse
from .models import Transcript, IntentResult
from .serializers import TranscriptSerializer, IntentResultSerializer


@extend_schema(
    summary="Gestion des transcriptions",
    description="Stockage et récupération des transcriptions textuelles générées par STT à partir des chunks audio des entretiens."
)
class TranscriptViewSet(viewsets.ModelViewSet):
    queryset = Transcript.objects.all()
    serializer_class = TranscriptSerializer


@extend_schema(
    summary="Gestion des résultats d'intention",
    description="Analyse des intentions et classification des réponses candidates (techniques, comportementales, etc.) via LLM."
)
class IntentResultViewSet(viewsets.ModelViewSet):
    queryset = IntentResult.objects.all()
    serializer_class = IntentResultSerializer
