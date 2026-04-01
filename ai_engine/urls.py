from django.urls import path, include
from rest_framework.routers import SimpleRouter  
from . import views

router = SimpleRouter()  
router.register(r'transcripts', views.TranscriptViewSet)
router.register(r'intents', views.IntentResultViewSet)

urlpatterns = [
    path('', include(router.urls)),
]