"""
ASGI config for VOX_HIRE project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.0/howto/deployment/asgi/
"""

import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import interviews.urls
import realtime.urls  # Import pour additional WS

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'VOX_HIRE.settings')

django_asgi_app = get_asgi_application()

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": AuthMiddlewareStack(
        URLRouter(
            interviews.urls.websocket_urlpatterns + realtime.urls.websocket_urlpatterns
        )
    ),
})
