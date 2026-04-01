from django.urls import re_path
from . import views

websocket_urlpatterns = [
    re_path(r'ws/audio-stream/$', views.AudioStreamConsumer.as_asgi()),
]

urlpatterns = []