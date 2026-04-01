from django.urls import path, include
from rest_framework.routers import SimpleRouter 
from . import views

router = SimpleRouter()  
router.register(r'chunks', views.AudioChunkViewSet)

urlpatterns = [
    path('', include(router.urls)),
]