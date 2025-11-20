from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Q, Count, Sum, F
from django.utils import timezone
from datetime import datetime, timedelta
from .models import (
    Member, Event, EventRegistration, Resource, ResourceBooking,
    TrainingProgram, TrainingEnrollment, CTFCompetition, CTFChallenge, CTFSubmission,
    FinancialTransaction, ResearchProject, Partnership, AwarenessCampaign,
    Document, Notification, Achievement, CTFRegistration, CTFLeaderboard,
    CTFAnnouncement, ForumCategory, ForumTopic, ForumReply, BlogPost, BlogComment,
    CTFSponsor, UserContent, UserPoints
)
from .forms import (
    MemberRegistrationForm, MemberProfileForm, EventForm, EventRegistrationForm,
    ResourceBookingForm, TrainingProgramForm, TrainingEnrollmentForm,
    CTFCompetitionForm, CTFChallengeForm, CTFSubmissionForm, FinancialTransactionForm,
    ResearchProjectForm, PartnershipForm, AwarenessCampaignForm,
    DocumentForm, NotificationForm, ForumTopicForm, ForumReplyForm,
    BlogPostForm, BlogCommentForm, UserContentForm
)


def home(request):
    # Dashboard data - only count approved members
    total_members = Member.objects.filter(is_active=True, approval_status='approved').count()
    upcoming_events = Event.objects.filter(date__gte=timezone.now(), is_active=True)[:5]
    recent_activities = Event.objects.filter(date__lte=timezone.now()).order_by('-date')[:3]

    context = {
        'total_members': total_members,
        'upcoming_events': upcoming_events,
        'recent_activities': recent_activities,
    }
    return render(request, 'home.html', context)


def about(request):
    return render(request, 'about.html')


@login_required
def activities(request):
    events = Event.objects.filter(is_active=True).order_by('date')
    user_registrations = []

    if hasattr(request.user, 'member'):
        user_registrations = EventRegistration.objects.filter(
            member=request.user.member
        ).values_list('event_id', flat=True)

    context = {
        'events': events,
        'user_registrations': user_registrations,
    }
    return render(request, 'activities.html', context)


@login_required
def event_detail(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    is_registered = False
    can_register = False

    if hasattr(request.user, 'member'):
        is_registered = EventRegistration.objects.filter(
            event=event, member=request.user.member
        ).exists()
        can_register = event.is_registration_open and not is_registered

    context = {
        'event': event,
        'is_registered': is_registered,
        'can_register': can_register,
    }
    return render(request, 'event_detail.html', context)


@login_required
def register_for_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    if not hasattr(request.user, 'member'):
        messages.error(request, 'You must be a member to register for events.')
        return redirect('event_detail', event_id=event_id)

    if not event.is_registration_open:
        messages.error(request, 'Registration is closed for this event.')
        return redirect('event_detail', event_id=event_id)

    if EventRegistration.objects.filter(event=event, member=request.user.member).exists():
        messages.warning(request, 'You are already registered for this event.')
        return redirect('event_detail', event_id=event_id)

    EventRegistration.objects.create(event=event, member=request.user.member)
    # Award points for event participation
    user_points = UserPoints.get_or_create(request.user)
    user_points.add_points(5, 'event_participation')
    messages.success(request, f'Successfully registered for {event.title}!')
    return redirect('event_detail', event_id=event_id)


@login_required
def membership(request):
    members = Member.objects.filter(is_active=True, approval_status='approved').select_related('user')
    context = {'members': members}
    return render(request, 'membership.html', context)


@login_required
def member_profile(request, member_id=None):
    if member_id:
        member = get_object_or_404(Member, id=member_id)
    else:
        member = request.user.member

    achievements = Achievement.objects.filter(member=member)
    projects = ResearchProject.objects.filter(
        Q(lead_researcher=member) | Q(team_members=member)
    ).distinct()
    events_attended = EventRegistration.objects.filter(
        member=member, attended=True
    ).select_related('event')

    context = {
        'member': member,
        'achievements': achievements,
        'projects': projects,
        'events_attended': events_attended,
        'is_own_profile': member == request.user.member,
    }
    return render(request, 'member_profile.html', context)


@login_required
def resources(request):
    resources = Resource.objects.filter(is_available=True)
    user_bookings = []

    if hasattr(request.user, 'member'):
        user_bookings = ResourceBooking.objects.filter(
            member=request.user.member,
            start_date__gte=timezone.now()
        ).values_list('resource_id', flat=True)

    context = {
        'resources': resources,
        'user_bookings': user_bookings,
    }
    return render(request, 'resources.html', context)


@login_required
def book_resource(request, resource_id):
    resource = get_object_or_404(Resource, id=resource_id, is_available=True)

    if request.method == 'POST':
        form = ResourceBookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)
            booking.resource = resource
            booking.member = request.user.member
            booking.save()
            messages.success(request, f'Successfully booked {resource.name}!')
            return redirect('resources')
    else:
        form = ResourceBookingForm()

    context = {
        'resource': resource,
        'form': form,
    }
    return render(request, 'book_resource.html', context)


@login_required
def training_programs(request):
    programs = TrainingProgram.objects.filter(is_active=True).order_by('start_date')
    user_enrollments = []

    if hasattr(request.user, 'member'):
        user_enrollments = TrainingEnrollment.objects.filter(
            member=request.user.member
        ).values_list('training_id', flat=True)

    context = {
        'programs': programs,
        'user_enrollments': user_enrollments,
    }
    return render(request, 'training_programs.html', context)


@login_required
def enroll_training(request, program_id):
    program = get_object_or_404(TrainingProgram, id=program_id, is_active=True)

    if not hasattr(request.user, 'member'):
        messages.error(request, 'You must be a member to enroll in training programs.')
        return redirect('training_programs')

    if TrainingEnrollment.objects.filter(training=program, member=request.user.member).exists():
        messages.warning(request, 'You are already enrolled in this program.')
        return redirect('training_programs')

    TrainingEnrollment.objects.create(training=program, member=request.user.member)
    # Award points for training completion
    user_points = UserPoints.get_or_create(request.user)
    user_points.add_points(10, 'training_completion')
    messages.success(request, f'Successfully enrolled in {program.title}!')
    return redirect('training_programs')


@login_required
def ctf_competitions(request):
    now = timezone.now()
    competitions = CTFCompetition.objects.filter(status__in=['upcoming', 'active', 'completed']).order_by('start_date')

    # Separate competitions by status
    upcoming_competitions = competitions.filter(start_date__gt=now)
    active_competitions = competitions.filter(start_date__lte=now, end_date__gt=now)
    past_competitions = competitions.filter(end_date__lte=now)

    # Calculate stats
    total_participants = CTFRegistration.objects.filter(competition__in=competitions).count()
    total_prize_pool = competitions.aggregate(total=Sum('total_prize_pool'))['total'] or 0

    context = {
        'competitions': competitions,
        'upcoming_competitions': upcoming_competitions,
        'active_competitions': active_competitions,
        'past_competitions': past_competitions,
        'total_participants': total_participants,
        'total_prize_pool': total_prize_pool,
    }
    return render(request, 'ctf_dashboard.html', context)


@login_required
def ctf_competition_detail(request, competition_id):
    competition = get_object_or_404(CTFCompetition, id=competition_id)
    is_registered = CTFRegistration.objects.filter(competition=competition, user=request.user).exists()
    can_register = competition.is_registration_open and not is_registered and competition.status == 'upcoming'

    # Get leaderboard
    leaderboard = CTFLeaderboard.objects.filter(competition=competition).order_by('-score')[:10]

    # Get announcements
    announcements = CTFAnnouncement.objects.filter(competition=competition).order_by('-created_at')

    context = {
        'competition': competition,
        'is_registered': is_registered,
        'can_register': can_register,
        'leaderboard': leaderboard,
        'announcements': announcements,
    }
    return render(request, 'ctf_competition_detail.html', context)


@login_required
def register_for_ctf(request, competition_id):
    competition = get_object_or_404(CTFCompetition, id=competition_id)

    if not competition.is_registration_open:
        messages.error(request, 'Registration is closed for this competition.')
        return redirect('ctf_competition_detail', competition_id=competition_id)

    if CTFRegistration.objects.filter(competition=competition, user=request.user).exists():
        messages.warning(request, 'You are already registered for this competition.')
        return redirect('ctf_competition_detail', competition_id=competition_id)

    CTFRegistration.objects.create(competition=competition, user=request.user)
    messages.success(request, f'Successfully registered for {competition.title}!')
    return redirect('ctf_competition_detail', competition_id=competition_id)


@login_required
def ctf_challenges(request, competition_id):
    competition = get_object_or_404(CTFCompetition, id=competition_id, status='active')
    challenges = CTFChallenge.objects.filter(competition=competition, is_active=True).order_by('points')

    # Get user's submissions
    user_submissions = CTFSubmission.objects.filter(
        challenge__competition=competition, user=request.user
    ).values_list('challenge_id', 'is_correct')

    submission_dict = {sub[0]: sub[1] for sub in user_submissions}

    context = {
        'competition': competition,
        'challenges': challenges,
        'submission_dict': submission_dict,
    }
    return render(request, 'ctf_challenges.html', context)


@login_required
def ctf_challenge_detail(request, challenge_id):
    challenge = get_object_or_404(CTFChallenge, id=challenge_id, is_active=True)
    competition = challenge.competition

    # Check if user is registered
    if not CTFRegistration.objects.filter(competition=competition, user=request.user).exists():
        messages.error(request, 'You must be registered for this competition to view challenges.')
        return redirect('ctf_competition_detail', competition_id=competition.id)

    # Check if competition is active
    if competition.status != 'active':
        messages.error(request, 'This competition is not currently active.')
        return redirect('ctf_competition_detail', competition_id=competition.id)

    # Get user's previous submission
    previous_submission = CTFSubmission.objects.filter(
        challenge=challenge, user=request.user
    ).first()

    if request.method == 'POST':
        form = CTFSubmissionForm(request.POST)
        if form.is_valid():
            submitted_flag = form.cleaned_data['submitted_flag']

            # Check if already solved
            if previous_submission and previous_submission.is_correct:
                messages.info(request, 'You have already solved this challenge!')
                return redirect('ctf_challenge_detail', challenge_id=challenge_id)

            # Check flag
            is_correct = submitted_flag == challenge.flag

            if is_correct:
                points = challenge.points
                # Create or update submission
                if previous_submission:
                    previous_submission.is_correct = True
                    previous_submission.points_earned = points
                    previous_submission.save()
                else:
                    CTFSubmission.objects.create(
                        challenge=challenge,
                        user=request.user,
                        submitted_flag=submitted_flag,
                        is_correct=True,
                        points_earned=points
                    )

                # Update leaderboard
                leaderboard, created = CTFLeaderboard.objects.get_or_create(
                    competition=competition, user=request.user,
                    defaults={'score': 0}
                )
                leaderboard.score += points
                leaderboard.save()

                # Award points for CTF submission
                user_points = UserPoints.get_or_create(request.user)
                user_points.add_points(points, 'ctf_submission')

                messages.success(request, f'Correct! You earned {points} points.')
            else:
                if previous_submission:
                    previous_submission.submitted_flag = submitted_flag
                    previous_submission.save()
                else:
                    CTFSubmission.objects.create(
                        challenge=challenge,
                        user=request.user,
                        submitted_flag=submitted_flag,
                        is_correct=False
                    )
                messages.error(request, 'Incorrect flag. Try again!')

            return redirect('ctf_challenge_detail', challenge_id=challenge_id)
    else:
        form = CTFSubmissionForm()

    context = {
        'challenge': challenge,
        'competition': competition,
        'form': form,
        'previous_submission': previous_submission,
    }
    return render(request, 'ctf_challenge_detail.html', context)


@login_required
def ctf_leaderboard(request, competition_id):
    competition = get_object_or_404(CTFCompetition, id=competition_id)
    leaderboard = CTFLeaderboard.objects.filter(competition=competition).order_by('-score', 'last_updated')

    context = {
        'competition': competition,
        'leaderboard': leaderboard,
    }
    return render(request, 'ctf_leaderboard.html', context)


@login_required
def research_projects(request):
    projects = ResearchProject.objects.all().order_by('-created_at')
    context = {'projects': projects}
    return render(request, 'research_projects.html', context)


@login_required
def partnerships(request):
    partnerships = Partnership.objects.filter(is_active=True).order_by('-created_at')
    context = {'partnerships': partnerships}
    return render(request, 'partnerships.html', context)


@login_required
def awareness_campaigns(request):
    campaigns = AwarenessCampaign.objects.filter(is_active=True).order_by('-start_date')
    context = {'campaigns': campaigns}
    return render(request, 'awareness_campaigns.html', context)


@login_required
def documents(request):
    documents = Document.objects.filter(
        Q(is_public=True) | Q(uploaded_by=request.user)
    ).order_by('-uploaded_at')
    context = {'documents': documents}
    return render(request, 'documents.html', context)


@login_required
def notifications(request):
    notifications = Notification.objects.filter(recipient=request.user).order_by('-created_at')
    unread_count = notifications.filter(is_read=False).count()

    # Mark as read if requested
    if request.method == 'POST':
        notification_id = request.POST.get('notification_id')
        if notification_id:
            notification = get_object_or_404(Notification, id=notification_id, recipient=request.user)
            notification.is_read = True
            notification.save()

    context = {
        'notifications': notifications,
        'unread_count': unread_count,
    }
    return render(request, 'notifications.html', context)


# Authentication views
def register(request):
    if request.method == 'POST':
        form = MemberRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, 'Registration submitted successfully! Your application is pending approval. You will receive an email notification once reviewed.')
            return redirect('home')
    else:
        form = MemberRegistrationForm()

    context = {'form': form}
    return render(request, 'register.html', context)


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            next_url = request.GET.get('next', 'home')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'login.html')


def user_logout(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('home')


@login_required
def profile(request):
    member = request.user.member

    if request.method == 'POST':
        form = MemberProfileForm(request.POST, instance=member)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    else:
        form = MemberProfileForm(instance=member)

    context = {
        'form': form,
        'member': member,
    }
    return render(request, 'profile.html', context)


# Admin views
@login_required
def admin_dashboard(request):
    try:
        is_admin = request.user.is_staff or (hasattr(request.user, 'member') and request.user.member.membership_type == 'admin')
    except Member.DoesNotExist:
        is_admin = request.user.is_staff

    if not is_admin:
        messages.error(request, 'Access denied.')
        return redirect('home')

    # Analytics data - only count approved members
    total_members = Member.objects.filter(is_active=True, approval_status='approved').count()
    total_events = Event.objects.filter(is_active=True)
    total_resources = Resource.objects.count()
    recent_registrations = EventRegistration.objects.select_related('member__user', 'event').order_by('-registered_at')[:10]
    
    # Get counts for dashboard stats
    events_count = total_events.count()
    active_competitions = CTFCompetition.objects.filter(status='active').count()

    # Financial summary
    total_income = FinancialTransaction.objects.filter(transaction_type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expenses = FinancialTransaction.objects.filter(transaction_type='expense').aggregate(Sum('amount'))['amount__sum'] or 0

    context = {
        'total_members': total_members,
        'total_events': events_count,
        'active_competitions': active_competitions,
        'total_resources': total_resources,
        'recent_registrations': recent_registrations,
        'total_income': total_income,
        'total_expenses': total_expenses,
        'net_balance': total_income - total_expenses,
    }
    return render(request, 'admin_dashboard.html', context)


@login_required
def manage_members(request):
    # Proper authorization check
    try:
        is_admin = request.user.is_staff or (hasattr(request.user, 'member') and request.user.member.membership_type == 'admin')
    except Exception:
        is_admin = request.user.is_staff
    
    if not is_admin:
        messages.error(request, 'Access denied.')
        return redirect('home')

    # Get all members with different approval statuses
    pending_members = Member.objects.filter(approval_status='pending').select_related('user')
    approved_members = Member.objects.filter(approval_status='approved', is_active=True).select_related('user')
    rejected_members = Member.objects.filter(approval_status='rejected').select_related('user')

    context = {
        'pending_members': pending_members,
        'approved_members': approved_members,
        'rejected_members': rejected_members,
    }
    return render(request, 'manage_members.html', context)


@login_required
def approve_member(request, member_id):
    if not request.user.is_staff:
        if not hasattr(request.user, 'member') or request.user.member.membership_type != 'admin':
            messages.error(request, 'Access denied.')
            return redirect('home')

    member = get_object_or_404(Member, id=member_id, approval_status='pending')
    member.approval_status = 'approved'
    member.approved_by = request.user
    member.approved_at = timezone.now()
    member.save()

    # Create notification for the approved member
    Notification.objects.create(
        title='Membership Approved',
        message=f'Congratulations! Your membership application for BDU CyberSec Club has been approved. Welcome to our cybersecurity community!',
        notification_type='achievement',
        recipient=member.user
    )

    messages.success(request, f'Member {member.user.get_full_name()} has been approved.')
    return redirect('manage_members')


@login_required
def reject_member(request, member_id):
    if not request.user.is_staff:
        if not hasattr(request.user, 'member') or request.user.member.membership_type != 'admin':
            messages.error(request, 'Access denied.')
            return redirect('home')

    member = get_object_or_404(Member, id=member_id, approval_status='pending')

    if request.method == 'POST':
        rejection_reason = request.POST.get('rejection_reason', '')
        member.approval_status = 'rejected'
        member.rejection_reason = rejection_reason
        member.approved_by = request.user
        member.approved_at = timezone.now()
        member.save()

        # Create notification for the rejected member
        message = f'Your membership application for BDU CyberSec Club has been reviewed.'
        if rejection_reason:
            message += f' Reason: {rejection_reason}'
        message += ' Please contact the club administration for more information.'

        Notification.objects.create(
            title='Membership Application Update',
            message=message,
            notification_type='system',
            recipient=member.user
        )

        messages.success(request, f'Member {member.user.get_full_name()} has been rejected.')
        return redirect('manage_members')

    context = {'member': member}
    return render(request, 'reject_member.html', context)


@login_required
def delete_member(request, member_id):
    if not request.user.is_staff:
        if not hasattr(request.user, 'member') or request.user.member.membership_type != 'admin':
            messages.error(request, 'Access denied.')
            return redirect('home')

    member = get_object_or_404(Member, id=member_id)
    user_name = member.user.get_full_name()
    member.delete()
    messages.success(request, f'Member {user_name} has been deleted.')
    return redirect('manage_members')


@login_required
def manage_users(request):
    # Proper authorization check
    try:
        is_admin = request.user.is_staff or (hasattr(request.user, 'member') and request.user.member.membership_type == 'admin')
    except Exception:
        is_admin = request.user.is_staff
    
    if not is_admin:
        messages.error(request, 'Access denied.')
        return redirect('home')

    users = User.objects.all().select_related('member').order_by('-date_joined')
    context = {'users': users}
    return render(request, 'manage_users.html', context)


@login_required
def delete_user(request, user_id):
    if not request.user.is_staff:
        if not hasattr(request.user, 'member') or request.user.member.membership_type != 'admin':
            messages.error(request, 'Access denied.')
            return redirect('home')

    user = get_object_or_404(User, id=user_id)
    if user == request.user:
        messages.error(request, 'You cannot delete yourself.')
        return redirect('manage_users')

    user.delete()
    messages.success(request, f'User {user.username} has been deleted.')
    return redirect('manage_users')


@login_required
def send_announcement(request):
    if not request.user.is_staff:
        if not hasattr(request.user, 'member') or request.user.member.membership_type != 'admin':
            messages.error(request, 'Access denied.')
            return redirect('home')

    if request.method == 'POST':
        title = request.POST.get('title')
        message = request.POST.get('message', '').strip()
        target_audience = request.POST.get('target_audience', 'all')
        
        # Basic input validation
        if not title or not message:
            messages.error(request, 'Please provide both title and message.')
            return render(request, 'send_announcement.html', {})

        if title and message:
            # Get recipients based on target audience
            if target_audience == 'all':
                recipients = Member.objects.filter(approval_status='approved', is_active=True).select_related('user')
            elif target_audience == 'active':
                recipients = Member.objects.filter(approval_status='approved', is_active=True, membership_type='active').select_related('user')
            elif target_audience == 'executive':
                recipients = Member.objects.filter(approval_status='approved', is_active=True, membership_type__in=['executive', 'admin']).select_related('user')
            else:
                recipients = Member.objects.filter(approval_status='approved', is_active=True).select_related('user')

            # Create notifications for all recipients
            notifications_created = 0
            for member in recipients:
                Notification.objects.create(
                    title=title,
                    message=message,
                    notification_type='announcement',
                    recipient=member.user
                )
                notifications_created += 1

            messages.success(request, f'Announcement sent to {notifications_created} members.')
            return redirect('admin_dashboard')
        else:
            messages.error(request, 'Please provide both title and message.')

    context = {}
    return render(request, 'send_announcement.html', context)


@login_required
def create_event(request):
    if not request.user.is_staff:
        if not hasattr(request.user, 'member') or request.user.member.membership_type not in ['admin', 'executive']:
            messages.error(request, 'Access denied.')
            return redirect('home')

    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.created_by = request.user
            event.save()
            messages.success(request, 'Event created successfully!')
            return redirect('activities')
    else:
        form = EventForm()

    context = {'form': form}
    return render(request, 'create_event.html', context)


@login_required
def manage_finances(request):
    if not request.user.is_staff:
        if not hasattr(request.user, 'member') or request.user.member.membership_type not in ['admin', 'executive']:
            messages.error(request, 'Access denied.')
            return redirect('home')

    transactions = FinancialTransaction.objects.all().order_by('-date')
    context = {'transactions': transactions}
    return render(request, 'manage_finances.html', context)


@login_required
def add_transaction(request):
    if not request.user.is_staff:
        if not hasattr(request.user, 'member') or request.user.member.membership_type not in ['admin', 'executive']:
            messages.error(request, 'Access denied.')
            return redirect('home')

    if request.method == 'POST':
        form = FinancialTransactionForm(request.POST, request.FILES)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.recorded_by = request.user
            transaction.save()
            messages.success(request, 'Transaction recorded successfully!')
            return redirect('manage_finances')
    else:
        form = FinancialTransactionForm()

    context = {'form': form}
    return render(request, 'add_transaction.html', context)


# Forum views
@login_required
def forum_home(request):
    categories = ForumCategory.objects.filter(is_active=True).order_by('order')
    context = {'categories': categories}
    return render(request, 'forum_home.html', context)


@login_required
def forum_category(request, category_id):
    category = get_object_or_404(ForumCategory, id=category_id, is_active=True)
    topics = ForumTopic.objects.filter(category=category).order_by('-is_pinned', '-updated_at')
    context = {'category': category, 'topics': topics}
    return render(request, 'forum_category.html', context)


@login_required
def forum_topic(request, topic_id):
    topic = get_object_or_404(ForumTopic, id=topic_id)
    topic.views += 1
    topic.save()

    replies = ForumReply.objects.filter(topic=topic).order_by('created_at')

    if request.method == 'POST':
        form = ForumReplyForm(request.POST)
        if form.is_valid():
            reply = form.save(commit=False)
            reply.topic = topic
            reply.author = request.user
            reply.save()
            # Award points for forum post
            user_points = UserPoints.get_or_create(request.user)
            user_points.add_points(5, 'forum_post')
            topic.updated_at = timezone.now()
            topic.save()
            messages.success(request, 'Reply posted successfully!')
            return redirect('forum_topic', topic_id=topic_id)
    else:
        form = ForumReplyForm()

    context = {
        'topic': topic,
        'replies': replies,
        'form': form,
    }
    return render(request, 'forum_topic.html', context)


@login_required
def create_forum_topic(request):
    if request.method == 'POST':
        form = ForumTopicForm(request.POST)
        if form.is_valid():
            topic = form.save(commit=False)
            topic.author = request.user
            topic.save()
            # Award points for forum post
            user_points = UserPoints.get_or_create(request.user)
            user_points.add_points(10, 'forum_post')
            messages.success(request, 'Topic created successfully!')
            return redirect('forum_topic', topic_id=topic.id)
    else:
        form = ForumTopicForm()

    context = {'form': form}
    return render(request, 'create_forum_topic.html', context)


# Blog views
def blog_home(request):
    posts = BlogPost.objects.filter(status='published', published_at__lte=timezone.now()).order_by('-published_at')
    context = {'posts': posts}
    return render(request, 'blog_home.html', context)


def blog_post_detail(request, slug):
    post = get_object_or_404(BlogPost, slug=slug, status='published', published_at__lte=timezone.now())
    comments = BlogComment.objects.filter(post=post, is_approved=True).order_by('created_at')

    if request.method == 'POST' and request.user.is_authenticated:
        form = BlogCommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()
            messages.success(request, 'Comment posted successfully!')
            return redirect('blog_post_detail', slug=slug)
    else:
        form = BlogCommentForm()

    context = {
        'post': post,
        'comments': comments,
        'form': form,
    }
    return render(request, 'blog_post_detail.html', context)


@login_required
def create_blog_post(request):
    if not request.user.is_staff and not hasattr(request.user, 'member') or request.user.member.membership_type not in ['admin', 'executive']:
        messages.error(request, 'Access denied.')
        return redirect('blog_home')

    if request.method == 'POST':
        form = BlogPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            if post.status == 'published' and not post.published_at:
                post.published_at = timezone.now()
            post.save()
            # Award points for blog post
            user_points = UserPoints.get_or_create(request.user)
            user_points.add_points(15, 'blog_post')
            messages.success(request, 'Blog post created successfully!')
            return redirect('blog_post_detail', slug=post.slug)
    else:
        form = BlogPostForm()

    context = {'form': form}
    return render(request, 'create_blog_post.html', context)


# User Content views
def user_content_home(request):
    contents = UserContent.objects.filter(is_public=True).order_by('-created_at')
    context = {'contents': contents}
    return render(request, 'user_content_home.html', context)


def user_content_detail(request, slug):
    content = get_object_or_404(UserContent, slug=slug, is_public=True)
    content.views += 1
    content.save()

    # Check if user liked this content
    user_liked = False
    if request.user.is_authenticated:
        user_liked = content.likes.filter(id=request.user.id).exists()

    context = {
        'content': content,
        'user_liked': user_liked,
    }
    return render(request, 'user_content_detail.html', context)


@login_required
def create_user_content(request):
    if request.method == 'POST':
        form = UserContentForm(request.POST, request.FILES)
        if form.is_valid():
            content = form.save(commit=False)
            content.author = request.user
            content.save()
            # Award points for user content
            user_points = UserPoints.get_or_create(request.user)
            user_points.add_points(10, 'user_content')
            messages.success(request, 'Content created successfully!')
            return redirect('user_content_detail', slug=content.slug)
    else:
        form = UserContentForm()

    context = {'form': form}
    return render(request, 'create_user_content.html', context)


@login_required
def like_user_content(request, content_id):
    content = get_object_or_404(UserContent, id=content_id, is_public=True)
    if content.likes.filter(id=request.user.id).exists():
        content.likes.remove(request.user)
        liked = False
    else:
        content.likes.add(request.user)
        liked = True

    return JsonResponse({'liked': liked, 'like_count': content.like_count})


# Admin CTF management views
@login_required
def create_ctf_competition(request):
    if not request.user.is_staff:
        if not hasattr(request.user, 'member') or request.user.member.membership_type not in ['admin', 'executive']:
            messages.error(request, 'Access denied.')
            return redirect('home')

    if request.method == 'POST':
        form = CTFCompetitionForm(request.POST)
        if form.is_valid():
            competition = form.save(commit=False)
            competition.organizer = request.user
            competition.save()
            messages.success(request, 'CTF Competition created successfully!')
            return redirect('ctf_competition_detail', competition_id=competition.id)
    else:
        form = CTFCompetitionForm()

    context = {'form': form}
    return render(request, 'create_ctf_competition.html', context)


@login_required
def create_ctf_challenge(request, competition_id):
    competition = get_object_or_404(CTFCompetition, id=competition_id)
    if not request.user.is_staff and request.user != competition.organizer:
        messages.error(request, 'Access denied.')
        return redirect('home')

    if request.method == 'POST':
        form = CTFChallengeForm(request.POST, request.FILES)
        if form.is_valid():
            challenge = form.save(commit=False)
            challenge.competition = competition
            challenge.save()
            messages.success(request, 'CTF Challenge created successfully!')
            return redirect('ctf_challenges', competition_id=competition.id)
    else:
        form = CTFChallengeForm()

    context = {'form': form, 'competition': competition}
    return render(request, 'create_ctf_challenge.html', context)


@login_required
def manage_forum_categories(request):
    if not request.user.is_staff:
        if not hasattr(request.user, 'member') or request.user.member.membership_type != 'admin':
            messages.error(request, 'Access denied.')
            return redirect('home')

    categories = ForumCategory.objects.all().order_by('order')
    context = {'categories': categories}
    return render(request, 'manage_forum_categories.html', context)


@login_required
def create_forum_category(request):
    if not request.user.is_staff:
        if not hasattr(request.user, 'member') or request.user.member.membership_type != 'admin':
            messages.error(request, 'Access denied.')
            return redirect('home')

    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        if name:
            ForumCategory.objects.create(name=name, description=description)
            messages.success(request, 'Forum category created successfully!')
            return redirect('manage_forum_categories')

    return render(request, 'create_forum_category.html')