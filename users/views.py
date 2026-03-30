from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse
from django.contrib.auth import logout
from django.shortcuts import redirect

from .serializers import UserRegisterSerializer, UserProfileSerializer, UserListSerializer

@extend_schema(
    summary="Inscription d'un nouvel utilisateur",
    description="Permet l'inscription d'un nouvel utilisateur avec email, username, password et phone. Retourne les données utilisateur. Accessible à tous.",
    request=UserRegisterSerializer,
    responses={201: OpenApiResponse(description="Utilisateur créé avec succès")}
)
class UserRegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        return Response({
            "message": "User registered successfully (stub)",
            "data": request.data
        }, status=status.HTTP_201_CREATED)


@extend_schema(
    summary="Déconnexion utilisateur",
    description="Déconnecte l'utilisateur authentifié en invalidant sa session."
)
class UserLogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        logout(request)
        return Response({"message": "Logged out successfully"})


@extend_schema(
    summary="Consulter profil utilisateur"
)
class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "user_id": request.user.id,
            "email": getattr(request.user, 'email', 'user@example.com'),
            "message": "User profile (stub)"
        })


@extend_schema(
    summary="Mise à jour profil utilisateur",
    description="Met à jour les informations du profil utilisateur (email, phone, photo de profil, etc.)."
)
class UserProfileUpdateView(UserProfileView):
    def patch(self, request):
        return Response({
            "message": "Profile updated (stub)",
            "data": request.data
        })


@extend_schema(
    summary="Upload du CV",
    description="Télécharge le fichier CV de l'utilisateur (multipart/form-data)."
)
class UserUploadCVView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        return Response({"message": "CV uploaded (stub - no file handling)"})


@extend_schema(
    summary="Télécharger CV utilisateur",
    description="Récupère le fichier CV de l'utilisateur connecté."
)
class UserDownloadCVView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({"message": "CV download (stub)"})


@extend_schema(
    summary="Supprimer CV utilisateur",
    description="Supprime le fichier CV associé au compte utilisateur."
)
class UserDeleteCVView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        return Response({"message": "CV deleted (stub)"})


@extend_schema(
    summary="Liste des utilisateurs",
    description="Retourne la liste de tous les utilisateurs (pour admin/recruteurs). Inclut id, email, statut actif."
)
class UserListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "users": [
                {"id": 1, "email": "admin@example.com", "is_active": True}
            ],
            "message": "User list (stub)"
        })


@extend_schema(
    summary="Activer un utilisateur",
    description="Active le compte d'un utilisateur spécifique via son ID (pour admin)."
)
class UserActivateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, user_id):
        return Response({"message": f"User {user_id} activated (stub)"})
