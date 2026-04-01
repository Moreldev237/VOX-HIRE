from rest_framework import viewsets
from drf_spectacular.utils import extend_schema, OpenApiResponse
from .models import AudioChunk, VADResult
from .serializers import AudioChunkSerializer, VADResultSerializer


@extend_schema(
    summary="Gestion des chunks audio",
    description="Stockage et gestion des segments audio bruts provenant du flux temps réel. Utilisé pour VAD (Voice Activity Detection), STT et analyse ultérieure. Supporte upload/retrieve/list/delete des chunks."
)
class AudioChunkViewSet(viewsets.ModelViewSet):
    queryset = AudioChunk.objects.all()
    serializer_class = AudioChunkSerializer

# VAD processing would be Celery task or WS handler
