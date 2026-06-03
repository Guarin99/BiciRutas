from rest_framework import serializers
from .models import Route, Like, Comment
from apps.users.serializers import UserSerializer


class RouteListSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = Route
        fields = [
            'id', 'author', 'title', 'difficulty', 'distance_km',
            'elevation_gain_m', 'estimated_duration_min', 'is_public',
            'cover_image', 'tags', 'likes_count', 'downloads_count', 'created_at',
        ]


class RouteDetailSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    coordinates = serializers.SerializerMethodField()

    def get_coordinates(self, obj):
        if obj.track:
            return [list(c) for c in obj.track.coords]
        return []

    class Meta:
        model = Route
        fields = [
            'id', 'author', 'title', 'description', 'difficulty',
            'gpx_file', 'coordinates', 'distance_km', 'elevation_gain_m',
            'elevation_loss_m', 'max_elevation_m', 'min_elevation_m',
            'estimated_duration_min', 'is_public', 'cover_image', 'tags',
            'likes_count', 'downloads_count', 'created_at', 'updated_at',
        ]


class RouteCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Route
        fields = [
            'id', 'title', 'description', 'difficulty', 'gpx_file',
            'is_public', 'cover_image', 'tags',
        ]
        read_only_fields = ['id']

    def create(self, validated_data):
        import gpxpy
        from django.contrib.gis.geos import LineString, Point

        gpx_file = validated_data['gpx_file']
        gpx = gpxpy.parse(gpx_file)

        points = []
        elevations = []
        for track in gpx.tracks:
            for segment in track.segments:
                for point in segment.points:
                    points.append((point.longitude, point.latitude))
                    if point.elevation is not None:
                        elevations.append(point.elevation)

        route = Route(**validated_data)
        route.author = self.context['request'].user

        if len(points) >= 2:
            route.track = LineString(points)
            route.start_point = Point(points[0])
            route.end_point = Point(points[-1])

        route.distance_km = round(gpx.length_3d() / 1000, 2)

        uphill, downhill = gpx.get_uphill_downhill()
        route.elevation_gain_m = round(uphill or 0, 1)
        route.elevation_loss_m = round(downhill or 0, 1)

        if elevations:
            route.max_elevation_m = round(max(elevations), 1)
            route.min_elevation_m = round(min(elevations), 1)

        route.save()
        return route


class CommentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ['id', 'user', 'body', 'created_at']
