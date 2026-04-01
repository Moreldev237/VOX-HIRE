from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

urlpatterns = [
    # Frontend pages
    path('', TemplateView.as_view(template_name='index.html'), name='home'),
    path('interview/<str:session_id>/', TemplateView.as_view(template_name='interview.html'), name='interview'),

    # Admin
    path('admin/', admin.site.urls),

    # API schema & docs
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/schema/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'), 
    path('api/schema/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    # App endpoints
    path('api/users/', include('users.urls')),
    path('api/interviews/', include('interviews.urls')),
    path('api/audio/', include('audio.urls')),
    path('api/ai_engine/', include('ai_engine.urls')),
    path('api/scoring/', include('scoring.urls')),
    path('api/realtime/', include('realtime.urls')),
]