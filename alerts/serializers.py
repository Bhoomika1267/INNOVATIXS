from rest_framework import serializers
from .models import Alert, Resource, CitizenReport, Volunteer, Mission

class AlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = Alert
        fields = [
            'id', 'title', 'description', 'level', 'status', 'lat', 'lon',
            'source', 'credibility_score', 'radius', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resource
        fields = ['id', 'name', 'type', 'contact', 'lat', 'lon', 'available', 'updated_at']
        read_only_fields = ['id', 'updated_at']


class CitizenReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = CitizenReport
        fields = ['id', 'name', 'phone', 'message', 'lat', 'lon', 'credibility_score', 'verified', 'created_at']
        read_only_fields = ['id', 'created_at']


class VolunteerSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField()
    class Meta:
        model = Volunteer
        fields = ['id', 'user', 'phone', 'location', 'skills', 'available', 'joined_at']
        read_only_fields = ['id', 'joined_at']


class MissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mission
        fields = ['id', 'title', 'description', 'report', 'volunteer', 'status', 'started_at', 'completed_at']
        read_only_fields = ['id', 'started_at', 'completed_at']
