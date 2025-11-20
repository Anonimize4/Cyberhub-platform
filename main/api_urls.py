from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .api_views import (
    CTFCompetitionViewSet, CTFChallengeViewSet,
    CTFSubmissionViewSet, CTFLeaderboardViewSet,
    CTFRegistrationViewSet, WebhookAPIView
)

router = DefaultRouter()
router.register(r'competitions', CTFCompetitionViewSet)
router.register(r'challenges', CTFChallengeViewSet)
router.register(r'submissions', CTFSubmissionViewSet)
router.register(r'leaderboard', CTFLeaderboardViewSet)
router.register(r'registrations', CTFRegistrationViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('webhook/', WebhookAPIView.as_view(), name='webhook'),
]
