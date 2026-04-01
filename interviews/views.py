from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication
from drf_spectacular.utils import extend_schema, OpenApiResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from .models import InterviewSession, InterviewQuestion, CandidateResponse, SessionFeedback
from .serializers import (
    InterviewSessionSerializer, 
    CreateInterviewSessionSerializer,
    InterviewQuestionSerializer,
    CandidateResponseSerializer,
    SessionFeedbackSerializer
)
import channels.layers
from asgiref.sync import async_to_sync
from channels.db import database_sync_to_async
from ai_engine.services import generate_questions, generate_feedback, analyze_response


@extend_schema(
    summary="Gestion complète des sessions d'entretien",
    description="Lifecycle complet des entretiens IA : création, démarrage, soumission réponses, génération feedback. Authentifié JWT, filtré par utilisateur propriétaire."
)
class InterviewSessionViewSet(viewsets.ModelViewSet):
    queryset = InterviewSession.objects.all() 
    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return InterviewSession.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action == 'create':
            return CreateInterviewSessionSerializer
        return InterviewSessionSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user, status='pending')

    @extend_schema(
        summary="Démarrer une session d'entretien",
        description="Passe la session en statut 'active', enregistre timestamp début. Génère questions initiales."
    )
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        session = self.get_object()
        if session.status != 'pending':
            return Response({'error': 'Session already started'}, status=status.HTTP_400_BAD_REQUEST)
        
        session.status = 'active'
        session.start_time = timezone.now()
        session.save()
        # Generate initial questions via LLM
        questions_data = generate_questions(session.job_position)
        for q_data in questions_data:
            InterviewQuestion.objects.create(
                session=session,
                order=q_data['order'],
                text=q_data['text'],
                category=q_data['category']
            )
        return Response(InterviewSessionSerializer(session).data)

    @extend_schema(
        summary="Soumettre une réponse candidate",
        description="Enregistre la réponse textuelle/audio à une question spécifique de la session."
    )
    @action(detail=True, methods=['post'])
    def submit_response(self, request, pk=None):
        session = self.get_object()
        serializer = CandidateResponseSerializer(data=request.data)
        if serializer.is_valid():
            response = serializer.save(question_id=request.data['question_id'])
            # TODO: Async scoring via Celery
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(
        summary="Générer feedback d'entretien",
        description="Génère et retourne le rapport AI final (forces, améliorations, scores) pour session terminée."
    )
    @action(detail=True, methods=['get'])
    def generate_feedback(self, request, pk=None):
        session = self.get_object()
        if session.status != 'completed':
            return Response({'error': 'Session must be completed'}, status=status.HTTP_400_BAD_REQUEST)
        
        if not hasattr(session, 'feedback'):
            # LLM feedback generation
            responses = []
            for resp in session.candidate_response_set.all():  # related_name='responses' on question, but aggregate
                responses.append({
                    'question': resp.question.text,
                    'transcript': resp.transcript
                })
            feedback_data = generate_feedback(responses)
            feedback = SessionFeedback.objects.create(
                session=session,
                strengths=feedback_data.get('strengths', ''),
                improvements=feedback_data.get('improvements', ''),
                technical_score=feedback_data.get('technical_score', 0),
                communication_score=feedback_data.get('communication_score', 0),
                overall_score=feedback_data.get('overall_score', 0),
                recommendations=feedback_data.get('recommendations', '')
            )
        serializer = SessionFeedbackSerializer(session.feedback)
        return Response(serializer.data)


"""
WebSocket Consumer pour les entretiens temps réel interactifs.
Gère le flux bidirectionnel : audio candidate -> AI processing -> feedback/questions.
"""
from channels.generic.websocket import AsyncWebsocketConsumer
import json
from channels.layers import get_channel_layer

class InterviewConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.session_id = self.scope['url_route']['kwargs']['session_id']
        self.session_group_name = f'interview_{self.session_id}'
        
        # Join session group
        await self.channel_layer.group_add(
            self.session_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.session_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        text_data_json = json.loads(text_data)
        message_type = text_data_json['type']
        
        if message_type == 'audio_chunk':
            # Forward audio to AI processing (STT, LLM)
            await self.channel_layer.group_send(
                self.session_group_name,
                {
                    'type': 'ai_response',
                    'response': 'Analyzing your answer... Next question: Tell me about a challenging project.',
                    'audio_url': '/media/ai_response.mp3'  # TODO: TTS
                }
            )

    async def ai_response(self, event):
        await self.send(text_data=json.dumps({
            'type': 'ai_message',
            'response': event['response'],
            'audio_url': event['audio_url']
        }))
