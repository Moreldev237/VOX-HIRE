from rest_framework import viewsets
from channels.generic.websocket import AsyncWebsocketConsumer
from drf_spectacular.utils import extend_schema, OpenApiResponse
from .models import StreamSession
from .serializers import StreamSessionSerializer
import base64
import json
import os
from io import BytesIO
import webrtcvad
from pydub import AudioSegment
from asgiref.sync import sync_to_async
from ai_engine.services import transcribe_audio, generate_tts, analyze_response


@extend_schema(
    summary="Gestion des sessions de streaming",
    description="Sessions de flux audio temps réel pour les entretiens. CRUD pour créer/liste les sessions de streaming."
)
class StreamSessionViewSet(viewsets.ModelViewSet):
    queryset = StreamSession.objects.all()
    serializer_class = StreamSessionSerializer


class AudioStreamConsumer(AsyncWebsocketConsumer):
    """
    WebSocket Consumer pour le streaming audio temps réel.
    Complete voice-to-voice interview simulation using .env API key.
    Receive audio chunks (base64), VAD, STT, LLM analyze/generate response, TTS, send back b64 audio.
    """
    async def connect(self):
        await self.accept()
        self.current_question = "Parlez-moi de vous en quelques mots."  # Initial French question
        self.sample_rate = 16000
        self.frame_duration = 30  # ms
        self.vad = webrtcvad.Vad(2)  # Mode 2 aggressive

    async def disconnect(self, close_code):
        pass

    async def receive(self, text_data):
        data = json.loads(text_data)
        if data['type'] == 'audio_chunk':
            try:
                audio_b64 = data['audio_data']
                audio_bytes = base64.b64decode(audio_b64)
                # Mock VAD - assume speech for simulation (real: frame by frame)
                is_speech = len(audio_bytes) > 1000  # simple length check
                if is_speech:
                    transcript = transcribe_audio(audio_bytes)
                    analysis = analyze_response(transcript, self.current_question)
                    feedback_text = f"Merci. Votre score est {analysis['intent_score']:.1f}/10. Analyse: {analysis['summary']}"
                    next_question = "Quelle est votre expérience avec Django et Python ?"
                    ai_text = f"{feedback_text}. Prochaine question : {next_question}"
                    ai_audio_bytes = generate_tts(ai_text)
                    ai_b64 = base64.b64encode(ai_audio_bytes).decode()
                    response_data = {
                        'type': 'ai_message',
                        'transcript': transcript,
                        'analysis': analysis,
                        'ai_audio_b64': ai_b64,
                        'next_question': next_question
                    }
                    await self.send(text_data=json.dumps(response_data))
                    self.current_question = next_question
            except Exception as e:
                await self.send(text_data=json.dumps({'type': 'error', 'message': str(e)}))

