from django.urls import path
from .views import (
    RouteListView, RouteCreateView, RouteDetailView,
    RouteDownloadView, ToggleLikeView, CommentListCreateView, MyRoutesView,
)

urlpatterns = [
    path('', RouteListView.as_view(), name='route-list'),
    path('create/', RouteCreateView.as_view(), name='route-create'),
    path('my/', MyRoutesView.as_view(), name='my-routes'),
    path('<int:pk>/', RouteDetailView.as_view(), name='route-detail'),
    path('<int:pk>/download/', RouteDownloadView.as_view(), name='route-download'),
    path('<int:pk>/like/', ToggleLikeView.as_view(), name='route-like'),
    path('<int:pk>/comments/', CommentListCreateView.as_view(), name='route-comments'),
]
