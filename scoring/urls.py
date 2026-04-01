from django.urls import path, include
from rest_framework.routers import SimpleRouter
from . import views

router = SimpleRouter()
router.register(r'metrics', views.ScoreMetricViewSet)

urlpatterns = [
    path('', include(router.urls)),
]

