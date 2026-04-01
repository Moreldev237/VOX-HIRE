from django.urls import path, re_path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'interviews'

router = DefaultRouter()
router.register(r'sessions', views.InterviewSessionViewSet)

websocket_urlpatterns = [
    re_path(r'ws/interview/(?P<session_id>\w+)/$', views.InterviewConsumer.as_asgi()),
]

urlpatterns = [
    path('', include(router.urls)),
]
