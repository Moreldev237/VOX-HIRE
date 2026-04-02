from channels.generic.websocket import AsyncWebsocketConsumer
import json
import base64
import os
from io import BytesIO
import webrtcvad
from pydub import AudioSegment
from asgiref.sync import sync_to_async
from ai_engine.services import transcribe_audio, generate_tts, analyze_response


class RealtimeConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()

    async def disconnect(self, close_code):
        pass

    async def receive(self, text_data):
        await self.send(text_data=json.dumps({
            'message': text_data
        }))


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
                    trans_result = transcribe_audio(audio_bytes)
                    if not trans_result['success']:
                        await self.send(text_data=json.dumps({
                            'type': 'error',
                            'message': trans_result['error']
                        }))
                        return
                    
                    transcript = trans_result['transcript']
                    analysis_result = analyze_response(transcript, self.current_question)
                    if not analysis_result['success']:
                        await self.send(text_data=json.dumps({
                            'type': 'warning',
                            'message': f"Analysis limited: {analysis_result['error']}. Proceeding with basic feedback.",
                            'transcript': transcript
                        }))
                        analysis = {'feedback': 'Analysis unavailable', 'score': 5}
                    else:
                        analysis = analysis_result['analysis']
                    
                    feedback_text = f"Merci. Votre score est {analysis.get('score', 5):.1f}/10. Analyse: {analysis.get('feedback', 'N/A')}"
                    next_question = "Quelle est votre expérience avec Django et Python ?"
                    ai_text = f"{feedback_text}. Prochaine question : {next_question}"
                    tts_result = generate_tts(ai_text)
                    if not tts_result['success']:
                        await self.send(text_data=json.dumps({
                            'type': 'warning',
                            'message': tts_result['error'],
                            'transcript': transcript,
                            'analysis': analysis
                        }))
                        return
                    
                    ai_audio_bytes = tts_result['audio']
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
