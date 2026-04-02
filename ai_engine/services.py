import os
from io import BytesIO
from openai import OpenAI

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from openai import RateLimitError, APIError
try:
    from faster_whisper import WhisperModel
    FASTER_WHISPER_AVAILABLE = True
except ImportError:
    FASTER_WHISPER_AVAILABLE = False

# Lazy global clients
_openai_client = None
_llm = None


def _get_openai_client():
    global _openai_client
    if _openai_client is None:
        _openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    return _openai_client


def _get_llm():
    global _llm
    if _llm is None:
        _llm = ChatOpenAI(
            model="gpt-4o-mini",
            api_key=os.getenv('OPENAI_API_KEY'),
            temperature=0.7
        )
    return _llm

_local_model = None

USE_LOCAL_WHISPER = os.getenv('USE_LOCAL_WHISPER', 'false').lower() == 'true'

def _get_local_model():
    global _local_model
    if _local_model is None and FASTER_WHISPER_AVAILABLE:
        _local_model = WhisperModel("small", device="auto", compute_type="int8")
    return _local_model


# =========================
# 🎤 SPEECH TO TEXT
# =========================
def transcribe_audio(audio_bytes):
    audio_file = BytesIO(audio_bytes)
    audio_file.name = 'audio.webm'

    try:
        client = _get_openai_client()
        transcript = client.audio.transcriptions.create(
            model="whisper-1",
            file=(audio_file.name, audio_bytes, 'audio/webm'),
            language='fr'
        )
        return {'success': True, 'transcript': transcript.text}
    except (RateLimitError, APIError) as e:
        error_str = str(e).lower()
        if 'quota' in error_str or 'insufficient_quota' in error_str:
            error_msg = "OpenAI quota exceeded. Check your plan and billing details: https://platform.openai.com/docs/guides/error-codes/api-errors"
        else:
            error_msg = f"OpenAI API error: {str(e)}"
        
        if USE_LOCAL_WHISPER and FASTER_WHISPER_AVAILABLE:
            try:
                model = _get_local_model()
                segments, info = model.transcribe(audio_file, language='fr')
                local_transcript = " ".join([seg.text for seg in segments])
                return {'success': True, 'transcript': local_transcript, 'source': 'local'}
            except Exception as local_err:
                return {'success': False, 'transcript': None, 'error': f"Local fallback failed: {str(local_err)}. {error_msg}"}
        else:
            return {'success': False, 'transcript': None, 'error': error_msg}


# =========================
# 🔊 TEXT TO SPEECH
# =========================
def generate_tts(text, voice='alloy'):
    try:
        response = _get_openai_client().audio.speech.create(
            model="tts-1-hd",
            voice=voice,
            input=text
        )
        return {'success': True, 'audio': response.content}
    except (RateLimitError, APIError) as e:
        return {'success': False, 'audio': None, 'error': f"TTS API error: {str(e)}"}


# =========================
# ❓ GENERATE QUESTIONS
# =========================
def generate_questions(job_position):
    parser = JsonOutputParser()

    prompt = ChatPromptTemplate.from_template(
        """
        Generate 5 job interview questions for the position: {position}.
        Return ONLY valid JSON like:
        {{"questions": ["q1", "q2", "q3", "q4", "q5"]}}
        """
    )

    chain = prompt | _get_llm() | parser

    result = chain.invoke({
        "position": job_position
    })

    return result


# =========================
#  ANALYZE RESPONSE
# =========================
def analyze_response(transcript, question):
    try:
        parser = JsonOutputParser()

        prompt = ChatPromptTemplate.from_template(
            """
            Question: {question}
            Response: {transcript}

            Analyse la réponse et retourne STRICTEMENT un JSON:
            {{
                "feedback": "string",
                "score": 0-10
            }}
            """
        )

        chain = prompt | _get_llm() | parser

        result = chain.invoke({
            "question": question,
            "transcript": transcript
        })
        return {'success': True, 'analysis': result}
    except (RateLimitError, APIError) as e:
        return {'success': False, 'analysis': None, 'error': f"Analysis API error: {str(e)}"}


# =========================
#  FINAL FEEDBACK
# =========================
def generate_feedback(responses):
    parser = JsonOutputParser()

    transcripts = "\n".join([
        f"Q: {r['question']} A: {r['transcript']}"
        for r in responses
    ])

    prompt = ChatPromptTemplate.from_template(
        """
        Voici un entretien :

        {transcripts}

        Donne un résumé structuré en JSON :
        {{
            "strengths": "string",
            "improvements": "string",
            "technical_score": 0-10,
            "communication_score": 0-10,
            "overall_score": 0-10
        }}
        """
    )

    chain = prompt | _get_llm() | parser

    return chain.invoke({
        "transcripts": transcripts
    })
