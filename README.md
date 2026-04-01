# 🎤 VoxHire — Recrutement Vocale grace a l'IA

##  Description
VoxHire est une application d’intelligence artificielle qui simule des entretiens d’embauche en temps réel via la voix.  
L’utilisateur parle, l’IA analyse ses réponses, pose des questions adaptées et fournit un feedback complet.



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


##  Structure du projet
backend/
-users/  Authentification & profils
-interviews/  Sessions d’entretien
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
- Simulation d’entretien dynamique
- Adaptation des questions selon réponses
- Détection d’intention et d’émotion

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

## 👨‍💻 Auteur

Projet conçu pour construire une IA de recrutement vocale moderne, scalable et temps réel.  
**Auteur : MORELDEV237**


# lancer simultanément
## Django HTTP → python manage.py runserver
## ASGI WebSocket → uvicorn VOX_HIRE.asgi:application --reload
## Celery worker → celery -A VOX_HIRE worker -l info
## Redis → redis-server

**💡 Astuce : tu peux utiliser tmux ou screen pour tout garder en parallèle.**