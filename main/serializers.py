from rest_framework import serializers
from .models import (
    CTFCompetition, CTFChallenge, CTFSubmission,
    CTFLeaderboard, CTFRegistration
)


class CTFCompetitionSerializer(serializers.ModelSerializer):
    class Meta:
        model = CTFCompetition
        fields = '__all__'
        read_only_fields = ['created_at', 'updated_at']


class CTFChallengeSerializer(serializers.ModelSerializer):
    class Meta:
        model = CTFChallenge
        fields = '__all__'
        read_only_fields = ['created_at']


class CTFSubmissionSerializer(serializers.ModelSerializer):
    challenge_title = serializers.CharField(source='challenge.title', read_only=True)
    user_username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = CTFSubmission
        fields = '__all__'
        read_only_fields = ['submitted_at', 'points_earned']


class CTFLeaderboardSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user.username', read_only=True)
    competition_title = serializers.CharField(source='competition.title', read_only=True)

    class Meta:
        model = CTFLeaderboard
        fields = '__all__'
        read_only_fields = ['last_updated']


class CTFRegistrationSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user.username', read_only=True)
    competition_title = serializers.CharField(source='competition.title', read_only=True)

    class Meta:
        model = CTFRegistration
        fields = '__all__'
        read_only_fields = ['registered_at']