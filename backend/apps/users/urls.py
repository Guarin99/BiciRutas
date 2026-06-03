from django.urls import path
from .views import CurrentUserView, UserProfileUpdateView, PublicUserView

urlpatterns = [
    path('me/', CurrentUserView.as_view(), name='current-user'),
    path('me/profile/', UserProfileUpdateView.as_view(), name='update-profile'),
    path('<str:username>/', PublicUserView.as_view(), name='public-user'),
]
