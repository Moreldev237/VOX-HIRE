
from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

urlpatterns = [
    #  Authentification
    path('register/', views.UserRegisterView.as_view(), name='user-register'),
    path('login/', TokenObtainPairView.as_view(), name='token-obtain-pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('logout/', views.UserLogoutView.as_view(), name='user-logout'),

    #  Profil utilisateur
    path('profile/', views.UserProfileView.as_view(), name='user-profile'),
    path('profile/update/', views.UserProfileUpdateView.as_view(), name='user-profile-update'),

    #  Gestion CV
    path('upload-cv/', views.UserUploadCVView.as_view(), name='user-upload-cv'),
    path('cv/', views.UserDownloadCVView.as_view(), name='user-download-cv'),
    path('cv/delete/', views.UserDeleteCVView.as_view(), name='user-delete-cv'),

    #  Admin / recruteur
    path('list/', views.UserListView.as_view(), name='user-list'),
    path('activate/<int:user_id>/', views.UserActivateView.as_view(), name='user-activate'),
]