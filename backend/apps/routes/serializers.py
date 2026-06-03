from rest_framework import serializers
from rest_framework_gis.serializers import GeoFeatureModelSerializer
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

    class Meta:
        model = Route
        fields = '__all__'
        read_only_fields = ['author', 'likes_count', 'downloads_count', 'track', 'start_point', 'end_point']


class RouteCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Route
        fields = [
            'title', 'description', 'difficulty', 'gpx_file',
            'is_public', 'cover_image', 'tags',
        ]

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
