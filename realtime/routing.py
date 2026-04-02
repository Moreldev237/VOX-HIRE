from django.urls import re_path
from .consumers import RealtimeConsumer, AudioStreamConsumer

websocket_urlpatterns = [
    re_path(r'ws/realtime/$', RealtimeConsumer.as_asgi()),
    re_path(r'api/realtime/ws/audio-stream/', AudioStreamConsumer.as_asgi()),
]
