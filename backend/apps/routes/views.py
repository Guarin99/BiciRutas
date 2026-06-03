from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from .models import Route, Like, Comment
from .serializers import (
    RouteListSerializer, RouteDetailSerializer,
    RouteCreateSerializer, CommentSerializer,
)


class RouteListView(generics.ListAPIView):
    serializer_class = RouteListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = Route.objects.filter(is_public=True)
        difficulty = self.request.query_params.get('difficulty')
        if difficulty:
            qs = qs.filter(difficulty=difficulty)
        return qs


class RouteCreateView(generics.CreateAPIView):
    serializer_class = RouteCreateSerializer
    permission_classes = [permissions.IsAuthenticated]


class RouteDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Route.objects.all()
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return RouteCreateSerializer
        return RouteDetailSerializer

    def get_permissions(self):
        if self.request.method in ('PUT', 'PATCH', 'DELETE'):
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]


class RouteDownloadView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, pk):
        route = get_object_or_404(Route, pk=pk, is_public=True)
        route.downloads_count += 1
        route.save(update_fields=['downloads_count'])
        response = FileResponse(route.gpx_file, as_attachment=True, filename=f'{route.title}.gpx')
        return response


class ToggleLikeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        route = get_object_or_404(Route, pk=pk)
        like, created = Like.objects.get_or_create(user=request.user, route=route)
        if not created:
            like.delete()
            route.likes_count = max(0, route.likes_count - 1)
            route.save(update_fields=['likes_count'])
            return Response({'liked': False, 'likes_count': route.likes_count})
        route.likes_count += 1
        route.save(update_fields=['likes_count'])
        return Response({'liked': True, 'likes_count': route.likes_count}, status=status.HTTP_201_CREATED)


class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer

    def get_queryset(self):
        return Comment.objects.filter(route_id=self.kwargs['pk'])

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        route = get_object_or_404(Route, pk=self.kwargs['pk'])
        serializer.save(user=self.request.user, route=route)


class MyRoutesView(generics.ListAPIView):
    serializer_class = RouteListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Route.objects.filter(author=self.request.user)
