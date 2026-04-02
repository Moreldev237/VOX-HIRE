from django.urls import re_path
from . import consumers  # uniquement les consumers liés aux interviews

websocket_urlpatterns = [
    re_path(r'ws/interviews/$', consumers.InterviewConsumer.as_asgi()),
]