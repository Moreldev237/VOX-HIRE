import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import interviews.routing
import realtime.routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'VOX_HIRE.settings')

django_asgi_app = get_asgi_application()

application = ProtocolTypeRouter({
    "http": django_asgi_app,
    "websocket": AuthMiddlewareStack(
        URLRouter(
            interviews.routing.websocket_urlpatterns +
            realtime.routing.websocket_urlpatterns
        )
    ),
})