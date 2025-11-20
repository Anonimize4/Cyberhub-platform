from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.utils import timezone
import uuid


class Member(models.Model):
    MEMBERSHIP_TYPES = [
        ('general', 'General Member'),
        ('active', 'Active Member'),
        ('executive', 'Executive Member'),
        ('admin', 'Administrator')
    ]

    APPROVAL_STATUS = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    membership_type = models.CharField(max_length=20, choices=MEMBERSHIP_TYPES, default='general')
    approval_status = models.CharField(max_length=20, choices=APPROVAL_STATUS, default='pending')
    joined_date = models.DateField(default=timezone.now)
    bio = models.TextField(blank=True)
    student_id = models.CharField(max_length=20, blank=True)
    department = models.CharField(max_length=100, blank=True)
    year_of_study = models.IntegerField(null=True, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    skills = models.TextField(blank=True)
    profile_image = models.URLField(blank=True, help_text="Profile image URL. Leave blank for default avatar.")
    is_active = models.BooleanField(default=True)
    membership_fee_paid = models.BooleanField(default=False)
    fee_amount = models.DecimalField(max_digits=8, decimal_places=2, default=50.00, help_text="Membership fee in ETB")
    payment_date = models.DateField(null=True, blank=True)
    approved_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='approved_members')
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.membership_type}"

    @property
    def profile_image_url(self):
        """Return profile image URL or default avatar"""
        if self.profile_image:
            return self.profile_image
        # Generate default avatar based on user ID (TryHackMe style)
        avatar_id = self.user.id % 20 + 1  # 20 different default avatars
        return f"https://api.dicebear.com/7.x/bottts/svg?seed={self.user.username}&backgroundColor=00ff88&color=000000"

    @property
    def display_name(self):
        """Return user's full name or username"""
        return self.user.get_full_name() or self.user.username


class Event(models.Model):
    EVENT_CATEGORIES = [
        ('workshop', 'Workshop'),
        ('competition', 'Competition'),
        ('ctf', 'CTF Challenge'),
        ('seminar', 'Seminar'),
        ('meeting', 'Meeting'),
        ('training', 'Training Session'),
        ('awareness', 'Awareness Campaign'),
        ('other', 'Other')
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    date = models.DateTimeField()
    end_date = models.DateTimeField(null=True, blank=True)
    location = models.CharField(max_length=200, blank=True)
    virtual_link = models.URLField(blank=True)
    category = models.CharField(max_length=50, choices=EVENT_CATEGORIES)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    max_participants = models.IntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    registration_deadline = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title

    @property
    def is_registration_open(self):
        if self.registration_deadline:
            return timezone.now() < self.registration_deadline
        return True


class EventRegistration(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    registered_at = models.DateTimeField(default=timezone.now)
    attended = models.BooleanField(default=False)
    check_in_time = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ['event', 'member']

    def __str__(self):
        return f"{self.member.user.username} - {self.event.title}"


class Resource(models.Model):
    RESOURCE_CATEGORIES = [
        ('infrastructure', 'Infrastructure'),
        ('training', 'Training Materials'),
        ('financial', 'Financial'),
        ('equipment', 'Equipment'),
        ('software', 'Software'),
        ('other', 'Other')
    ]

    name = models.CharField(max_length=200)
    description = models.TextField()
    quantity = models.IntegerField(default=1)
    available_quantity = models.IntegerField(default=1)
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=50, choices=RESOURCE_CATEGORIES)
    location = models.CharField(max_length=200, blank=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name


class ResourceBooking(models.Model):
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name='bookings')
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    purpose = models.TextField()
    approved = models.BooleanField(default=False)
    approved_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.resource.name} - {self.member.user.username}"


class TrainingProgram(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    instructor = models.ForeignKey(User, on_delete=models.CASCADE)
    start_date = models.DateField()
    end_date = models.DateField()
    max_participants = models.IntegerField(null=True, blank=True)
    prerequisites = models.TextField(blank=True)
    materials_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title


class TrainingEnrollment(models.Model):
    training = models.ForeignKey(TrainingProgram, on_delete=models.CASCADE, related_name='enrollments')
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    enrolled_at = models.DateTimeField(default=timezone.now)
    completed = models.BooleanField(default=False)
    completion_date = models.DateField(null=True, blank=True)
    progress_percentage = models.IntegerField(default=0, validators=[MinValueValidator(0)])

    class Meta:
        unique_together = ['training', 'member']

    def __str__(self):
        return f"{self.member.user.username} - {self.training.title}"


class FinancialTransaction(models.Model):
    TRANSACTION_TYPES = [
        ('income', 'Income'),
        ('expense', 'Expense'),
        ('membership_fee', 'Membership Fee'),
        ('event_fee', 'Event Fee'),
        ('sponsorship', 'Sponsorship'),
        ('grant', 'Grant'),
        ('other', 'Other')
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    date = models.DateField()
    member = models.ForeignKey(Member, null=True, blank=True, on_delete=models.SET_NULL)
    event = models.ForeignKey(Event, null=True, blank=True, on_delete=models.SET_NULL)
    recorded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    receipt = models.FileField(upload_to='receipts/', null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.transaction_type} - {self.amount}"


class ResearchProject(models.Model):
    STATUS_CHOICES = [
        ('proposed', 'Proposed'),
        ('approved', 'Approved'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled')
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    lead_researcher = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='led_projects')
    team_members = models.ManyToManyField(Member, related_name='research_projects')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='proposed')
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    budget = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    funding_source = models.CharField(max_length=200, blank=True)
    deliverables = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title


class Partnership(models.Model):
    PARTNERSHIP_TYPES = [
        ('industry', 'Industry Partner'),
        ('academic', 'Academic Institution'),
        ('government', 'Government Agency'),
        ('ngo', 'NGO'),
        ('other', 'Other')
    ]

    name = models.CharField(max_length=200)
    organization_type = models.CharField(max_length=20, choices=PARTNERSHIP_TYPES)
    contact_person = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15, blank=True)
    website = models.URLField(blank=True)
    partnership_details = models.TextField()
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name


class AwarenessCampaign(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    start_date = models.DateField()
    end_date = models.DateField()
    target_audience = models.CharField(max_length=200)
    goals = models.TextField()
    budget = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    coordinator = models.ForeignKey(User, on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title


class Document(models.Model):
    DOCUMENT_TYPES = [
        ('research', 'Research Paper'),
        ('presentation', 'Presentation'),
        ('manual', 'Manual/Guide'),
        ('certificate', 'Certificate'),
        ('report', 'Report'),
        ('other', 'Other')
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES)
    file = models.FileField(upload_to='documents/')
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    is_public = models.BooleanField(default=False)
    tags = models.CharField(max_length=500, blank=True)
    uploaded_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title


class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('announcement', 'Announcement'),
        ('event_reminder', 'Event Reminder'),
        ('deadline', 'Deadline Alert'),
        ('achievement', 'Achievement'),
        ('system', 'System Message')
    ]

    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    recipient = models.ForeignKey(User, on_delete=models.CASCADE)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)
    event = models.ForeignKey(Event, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return f"{self.notification_type} - {self.title}"


class Achievement(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE, related_name='achievements')
    title = models.CharField(max_length=200)
    description = models.TextField()
    date_earned = models.DateField()
    certificate = models.FileField(upload_to='certificates/', null=True, blank=True)
    issued_by = models.CharField(max_length=100)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.member.user.username} - {self.title}"


# Enhanced CTF Competition Board (HackTheBox-style dashboard)
class CTFCompetition(models.Model):
    COMPETITION_TYPES = [
        ('jeopardy', 'Jeopardy Style'),
        ('attack_defense', 'Attack-Defense'),
        ('king_of_the_hill', 'King of the Hill'),
        ('mixed', 'Mixed')
    ]

    STATUS_CHOICES = [
        ('upcoming', 'Upcoming'),
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled')
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    competition_type = models.CharField(max_length=20, choices=COMPETITION_TYPES, default='jeopardy')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='upcoming')

    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    registration_deadline = models.DateTimeField()

    # Competition details
    max_participants = models.IntegerField(null=True, blank=True)
    teams_allowed = models.BooleanField(default=False)
    max_team_size = models.IntegerField(default=1)
    entry_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    # Scoring and prizes
    total_prize_pool = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    first_place_prize = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    second_place_prize = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    third_place_prize = models.DecimalField(max_digits=8, decimal_places=2, default=0)

    # Metadata
    organizer = models.ForeignKey(User, on_delete=models.CASCADE)
    rules = models.TextField(blank=True)
    format_details = models.TextField(blank=True)  # Detailed competition format
    requirements = models.TextField(blank=True)   # System requirements, prerequisites

    # Visibility and access
    is_public = models.BooleanField(default=True)
    requires_registration = models.BooleanField(default=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title

    @property
    def is_registration_open(self):
        if self.registration_deadline:
            return timezone.now() < self.registration_deadline
        return True

    @property
    def is_live(self):
        now = timezone.now()
        return self.start_date <= now <= self.end_date and self.status == 'active'

    @property
    def time_until_start(self):
        if self.start_date > timezone.now():
            return self.start_date - timezone.now()
        return None

    @property
    def time_remaining(self):
        if self.is_live:
            return self.end_date - timezone.now()
        return None


class CTFRegistration(models.Model):
    competition = models.ForeignKey(CTFCompetition, on_delete=models.CASCADE, related_name='registrations')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    team_name = models.CharField(max_length=100, blank=True)
    team_members = models.ManyToManyField(User, related_name='ctf_team_memberships', blank=True)
    registered_at = models.DateTimeField(default=timezone.now)
    is_confirmed = models.BooleanField(default=False)

    class Meta:
        unique_together = ['competition', 'user']

    def __str__(self):
        return f"{self.user.username} - {self.competition.title}"


class CTFLeaderboard(models.Model):
    competition = models.ForeignKey(CTFCompetition, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    team_name = models.CharField(max_length=100, blank=True)
    score = models.IntegerField(default=0)
    rank = models.IntegerField(default=0)
    last_updated = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ['competition', 'user']

    def __str__(self):
        return f"{self.user.username} - {self.competition.title} (Rank {self.rank})"


class CTFAnnouncement(models.Model):
    competition = models.ForeignKey(CTFCompetition, on_delete=models.CASCADE, related_name='announcements')
    title = models.CharField(max_length=200)
    content = models.TextField()
    is_important = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.competition.title} - {self.title}"


class CTFChallenge(models.Model):
    CHALLENGE_TYPES = [
        ('web', 'Web Exploitation'),
        ('crypto', 'Cryptography'),
        ('forensics', 'Digital Forensics'),
        ('reverse', 'Reverse Engineering'),
        ('pwn', 'Binary Exploitation'),
        ('misc', 'Miscellaneous'),
        ('osint', 'OSINT'),
    ]

    DIFFICULTY_LEVELS = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
        ('expert', 'Expert'),
    ]

    competition = models.ForeignKey(CTFCompetition, on_delete=models.CASCADE, related_name='challenges')
    title = models.CharField(max_length=200)
    description = models.TextField()
    challenge_type = models.CharField(max_length=20, choices=CHALLENGE_TYPES)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_LEVELS)
    points = models.IntegerField(default=100)
    flag = models.CharField(max_length=200)  # The correct flag
    hints = models.TextField(blank=True)
    files = models.FileField(upload_to='ctf_files/', blank=True, null=True)
    is_active = models.BooleanField(default=True)
    max_attempts = models.IntegerField(default=0)  # 0 = unlimited
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.title} - {self.competition.title}"


class CTFSubmission(models.Model):
    challenge = models.ForeignKey(CTFChallenge, on_delete=models.CASCADE, related_name='submissions')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    submitted_flag = models.CharField(max_length=200)
    is_correct = models.BooleanField(default=False)
    points_earned = models.IntegerField(default=0)
    submitted_at = models.DateTimeField(default=timezone.now)

    class Meta:
        unique_together = ['challenge', 'user']

    def __str__(self):
        return f"{self.user.username} - {self.challenge.title}"


class ForumCategory(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name_plural = "Forum Categories"

    def __str__(self):
        return self.name


class ForumTopic(models.Model):
    category = models.ForeignKey(ForumCategory, on_delete=models.CASCADE, related_name='topics')
    title = models.CharField(max_length=200)
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    is_pinned = models.BooleanField(default=False)
    is_locked = models.BooleanField(default=False)
    views = models.IntegerField(default=0)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title

    @property
    def reply_count(self):
        return self.replies.count()

    @property
    def last_reply(self):
        return self.replies.order_by('-created_at').first()


class ForumReply(models.Model):
    topic = models.ForeignKey(ForumTopic, on_delete=models.CASCADE, related_name='replies')
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Reply by {self.author.username} on {self.topic.title}"


class BlogPost(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived')
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    content = models.TextField()
    excerpt = models.TextField(blank=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    featured_image = models.URLField(blank=True)  # Use URL instead of ImageField
    tags = models.CharField(max_length=500, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.title

    @property
    def is_published(self):
        return self.status == 'published' and self.published_at and self.published_at <= timezone.now()


class BlogComment(models.Model):
    post = models.ForeignKey(BlogPost, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    is_approved = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Comment by {self.author.username} on {self.post.title}"


class UserContent(models.Model):
    CONTENT_TYPES = [
        ('writeup', 'CTF Writeup'),
        ('tutorial', 'Tutorial'),
        ('article', 'Article'),
        ('tool', 'Tool/Utility'),
        ('research', 'Research Note'),
        ('other', 'Other')
    ]

    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    content = models.TextField()  # Main content text
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES, default='writeup')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    tags = models.CharField(max_length=500, blank=True)
    file = models.FileField(upload_to='user_content/', blank=True, null=True)  # Optional file attachment
    is_public = models.BooleanField(default=True)
    views = models.IntegerField(default=0)
    likes = models.ManyToManyField(User, related_name='liked_content', blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.title} by {self.author.username}"

    @property
    def like_count(self):
        return self.likes.count()


class CTFSponsor(models.Model):
    competition = models.ForeignKey(CTFCompetition, on_delete=models.CASCADE, related_name='sponsors')
    name = models.CharField(max_length=200)
    logo_url = models.URLField(blank=True)  # Use URL instead of ImageField to avoid Pillow dependency
    website = models.URLField(blank=True)
    contribution_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name} - {self.competition.title}"


class UserPoints(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    total_points = models.IntegerField(default=0)
    level = models.IntegerField(default=1)

    # Activity breakdown
    forum_posts = models.IntegerField(default=0)
    blog_posts = models.IntegerField(default=0)
    user_content = models.IntegerField(default=0)
    ctf_submissions = models.IntegerField(default=0)
    event_participations = models.IntegerField(default=0)
    training_completions = models.IntegerField(default=0)

    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - Level {self.level} ({self.total_points} points)"

    def update_level(self):
        """Calculate level based on total points"""
        # Simple level calculation: level = floor(sqrt(points/10)) + 1
        import math
        self.level = max(1, int(math.sqrt(self.total_points / 10)) + 1)
        self.save()

    def add_points(self, points, activity_type):
        """Add points and update activity count"""
        self.total_points += points
        if activity_type == 'forum_post':
            self.forum_posts += 1
        elif activity_type == 'blog_post':
            self.blog_posts += 1
        elif activity_type == 'user_content':
            self.user_content += 1
        elif activity_type == 'ctf_submission':
            self.ctf_submissions += 1
        elif activity_type == 'event_participation':
            self.event_participations += 1
        elif activity_type == 'training_completion':
            self.training_completions += 1
        self.update_level()

    @classmethod
    def get_or_create(cls, user):
        """Get or create UserPoints for user"""
        obj, created = cls.objects.get_or_create(user=user)
        return obj
