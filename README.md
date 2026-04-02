# 🎤 VoxHire — Recrutement Vocale grace a l'IA

##  Description
VoxHire est une application d'intelligence artificielle qui simule des entretiens d'embauche en temps réel via la voix.  
L'utilisateur parle, l'IA analyse ses réponses, pose des questions adaptées et fournit un feedback complet.

##  Architecture globale

-🎤 Microphone (stream audio)
↓
-🔎 Voice Activity Detection (VAD)
↓
-⚡ Streaming Speech-to-Text (STT)
↓
-🧠 Intent & Emotion Detection
↓
-🧩 Context Builder (CV + Job + History)
↓
-🎯 Interview Engine
↓
-🧠 LLM (raisonnement + génération)
↓
-📊 Scoring Engine
↓
-🗣️ Text-to-Speech (TTS)
↓
-🔈 Speaker

##  Backend (Django)

### Stack principale
- Django → logique métier
- Django REST Framework → API REST
- Django Channels → WebSocket (temps réel)
- Redis → cache + broker
- PostgreSQL → base de données
- Celery → tâches asynchrones
- **Daphne → Serveur ASGI unifié (HTTP + WebSocket)**

##  Structure du projet
backend/
-users/  Authentification & profils
-interviews/  Sessions d'entretien
- audio/  Gestion du flux audio + VAD
- ai_engine/  STT, LLM, Intent detection
-scoring/  Évaluation & feedback
-realtime/  WebSocket (Channels)

##  Fonctionnalités principales

### 🎤 Vocal
- Streaming audio via WebSocket
- Détection de parole (VAD)
- Transcription temps réel (STT)

### 🧠 IA
- Simulation d'entretien dynamique
- Adaptation des questions selon réponses
- Détection d'intention et d'émotion

### 📊 Évaluation
- Score technique
- Score communication
- Feedback détaillé

### 🔊 Réponse vocale
- Génération de voix (TTS)
- Réponse fluide et naturelle

## 🔄 Flow technique

Client → WebSocket → Django Channels
→ Audio stream
→ VAD
→ STT (Whisper)
→ Intent Detection
→ LLM (Mistral/Qwen)
→ Interview Engine
→ Scoring (Celery)
→ TTS (Kokoro)
→ Audio retour client

## 🚀 Lancement (Daphne uniquement)

**Daphne gère maintenant TOUT : HTTP APIs + WebSockets en un seul serveur !**

```bash
# Prérequis : Redis & PostgreSQL doivent tourner

# Terminal 1: Redis
redis-server

# Terminal 2: Daphne (serveur principal ASGI)
daphne -b 0.0.0.0 -p 8000 VOX_HIRE.asgi:application -v 2

# Terminal 3: Celery worker (tâches async)
celery -A VOX_HIRE worker -l info
```

**💡 Astuce : Utilisez tmux ou screen pour lancer en parallèle.**

### Test
- Admin: http://localhost:8000/admin/
- API: http://localhost:8000/api/schema/swagger-ui/
- WebSocket: Via frontend (vox-real.html)

## 👨‍💻 Auteur

**Auteur : MORELDEV237**

*Projet optimisé pour Daphne ASGI uniquement.*
