import os
from io import BytesIO
from openai import OpenAI

from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

# Global clients
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

llm = ChatOpenAI(
    model="gpt-4o-mini",
    api_key=os.getenv('OPENAI_API_KEY'),
    temperature=0.7
)

# =========================
# 🎤 SPEECH TO TEXT
# =========================
def transcribe_audio(audio_bytes):
    audio_file = BytesIO(audio_bytes)
    audio_file.name = 'audio.webm'

    transcript = client.audio.transcriptions.create(
        model="whisper-1",
        file=(audio_file.name, audio_bytes, 'audio/webm'),
        language='fr'
    )
    return transcript.text


# =========================
# 🔊 TEXT TO SPEECH
# =========================
def generate_tts(text, voice='alloy'):
    response = client.audio.speech.create(
        model="tts-1-hd",
        voice=voice,
        input=text
    )
    return response.content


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

    chain = prompt | llm | parser

    result = chain.invoke({
        "position": job_position
    })

    return result


# =========================
#  ANALYZE RESPONSE
# =========================
def analyze_response(transcript, question):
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

    chain = prompt | llm | parser

    return chain.invoke({
        "question": question,
        "transcript": transcript
    })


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

    chain = prompt | llm | parser

    return chain.invoke({
        "transcripts": transcripts
    })