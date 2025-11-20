from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.utils import timezone
import logging
from .models import (
    CTFCompetition, CTFChallenge, CTFSubmission, CTFLeaderboard,
    CTFRegistration, Member
)
from .serializers import (
    CTFCompetitionSerializer, CTFChallengeSerializer,
    CTFSubmissionSerializer, CTFLeaderboardSerializer,
    CTFRegistrationSerializer
)


class CTFCompetitionViewSet(viewsets.ModelViewSet):
    queryset = CTFCompetition.objects.all()
    serializer_class = CTFCompetitionSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=['post'])
    def start_competition(self, request, pk=None):
        competition = self.get_object()
        if competition.status == 'upcoming':
            competition.status = 'active'
            competition.save()
            return Response({'status': 'Competition started successfully'})
        return Response({'error': 'Competition cannot be started'}, status=400)

    @action(detail=True, methods=['post'])
    def end_competition(self, request, pk=None):
        competition = self.get_object()
        if competition.status == 'active':
            competition.status = 'completed'
            competition.save()
            return Response({'status': 'Competition ended successfully'})
        return Response({'error': 'Competition cannot be ended'}, status=400)


class CTFChallengeViewSet(viewsets.ModelViewSet):
    queryset = CTFChallenge.objects.all()
    serializer_class = CTFChallengeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = CTFChallenge.objects.all()
        competition_id = self.request.query_params.get('competition', None)
        if competition_id:
            queryset = queryset.filter(competition_id=competition_id)
        return queryset


class CTFSubmissionViewSet(viewsets.ModelViewSet):
    queryset = CTFSubmission.objects.all()
    serializer_class = CTFSubmissionSerializer
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        challenge_id = request.data.get('challenge')
        submitted_flag = request.data.get('submitted_flag')
        user = request.user

        challenge = get_object_or_404(CTFChallenge, id=challenge_id)

        # Check if user is registered for the competition
        registration = CTFRegistration.objects.filter(
            competition=challenge.competition, user=user
        ).first()
        if not registration:
            return Response({'error': 'User not registered for this competition'}, status=403)

        # Check if submission is correct
        is_correct = submitted_flag == challenge.flag

        # Create or update submission
        submission, created = CTFSubmission.objects.get_or_create(
            challenge=challenge,
            user=user,
            defaults={
                'submitted_flag': submitted_flag,
                'is_correct': is_correct,
                'points_earned': challenge.points if is_correct else 0
            }
        )

        if not created:
            submission.submitted_flag = submitted_flag
            submission.is_correct = is_correct
            submission.points_earned = challenge.points if is_correct else 0
            submission.save()

        # Update leaderboard if correct
        if is_correct:
            leaderboard, _ = CTFLeaderboard.objects.get_or_create(
                competition=challenge.competition,
                user=user,
                defaults={'score': 0}
            )
            leaderboard.score += challenge.points
            leaderboard.save()

        serializer = self.get_serializer(submission)
        return Response(serializer.data, status=201 if created else 200)


class CTFLeaderboardViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CTFLeaderboard.objects.all()
    serializer_class = CTFLeaderboardSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = CTFLeaderboard.objects.all()
        competition_id = self.request.query_params.get('competition', None)
        if competition_id:
            queryset = queryset.filter(competition_id=competition_id).order_by('-score')
        return queryset


class CTFRegistrationViewSet(viewsets.ModelViewSet):
    queryset = CTFRegistration.objects.all()
    serializer_class = CTFRegistrationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = CTFRegistration.objects.all()
        competition_id = self.request.query_params.get('competition', None)
        if competition_id:
            queryset = queryset.filter(competition_id=competition_id)
        return queryset


class WebhookAPIView(APIView):
    def get(self, request):
        logger = logging.getLogger(__name__)
        logger.info(f"Request received: {request.method} {request.path}")
        return Response({"message": "Welcome to the Cyburhub Platform!"})
