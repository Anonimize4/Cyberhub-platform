from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth.models import User
from .models import Member, Event, EventRegistration, ResourceBooking, TrainingProgram, TrainingEnrollment, CTFCompetition, CTFChallenge, CTFSubmission, FinancialTransaction, ResearchProject, Partnership, AwarenessCampaign, Document, Notification, ForumCategory, ForumTopic, ForumReply, BlogPost, BlogComment, UserContent


class MemberRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={
        'class': 'form-control',
        'style': 'color: #ffffff !important; background: rgba(20, 20, 20, 0.8) !important;'
    }))
    first_name = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'style': 'color: #ffffff !important; background: rgba(20, 20, 20, 0.8) !important;'
    }))
    last_name = forms.CharField(max_length=30, required=True, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'style': 'color: #ffffff !important; background: rgba(20, 20, 20, 0.8) !important;'
    }))
    student_id = forms.CharField(max_length=20, required=True, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'style': 'color: #ffffff !important; background: rgba(20, 20, 20, 0.8) !important;'
    }))
    department = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'style': 'color: #ffffff !important; background: rgba(20, 20, 20, 0.8) !important;'
    }))
    year_of_study = forms.IntegerField(required=True, widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'style': 'color: #ffffff !important; background: rgba(20, 20, 20, 0.8) !important;'
    }))
    phone = forms.CharField(max_length=15, required=True, widget=forms.TextInput(attrs={
        'class': 'form-control',
        'style': 'color: #ffffff !important; background: rgba(20, 20, 20, 0.8) !important;'
    }))
    password1 = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'style': 'color: #ffffff !important; background: rgba(20, 20, 20, 0.8) !important;'
    }))
    password2 = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'style': 'color: #ffffff !important; background: rgba(20, 20, 20, 0.8) !important;'
    }))

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'style': 'color: #ffffff !important; background: rgba(20, 20, 20, 0.8) !important;'
            }),
            'password1': forms.PasswordInput(attrs={
                'class': 'form-control',
                'style': 'color: #ffffff !important; background: rgba(20, 20, 20, 0.8) !important;'
            }),
            'password2': forms.PasswordInput(attrs={
                'class': 'form-control',
                'style': 'color: #ffffff !important; background: rgba(20, 20, 20, 0.8) !important;'
            }),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
            try:
                Member.objects.create(
                    user=user,
                    student_id=self.cleaned_data['student_id'],
                    department=self.cleaned_data['department'],
                    year_of_study=self.cleaned_data['year_of_study'],
                    phone=self.cleaned_data['phone']
                )
            except Exception as e:
                # If member creation fails, delete the user to maintain consistency
                user.delete()
                raise e
        return user


class MemberProfileForm(forms.ModelForm):
    class Meta:
        model = Member
        fields = ['student_id', 'department', 'year_of_study', 'phone', 'skills', 'bio']
        widgets = {
            'skills': forms.Textarea(attrs={'rows': 3}),
            'bio': forms.Textarea(attrs={'rows': 3}),
        }


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'description', 'date', 'end_date', 'location', 'virtual_link', 'category', 'max_participants', 'registration_deadline']
        widgets = {
            'date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'registration_deadline': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'description': forms.Textarea(attrs={'rows': 4}),
        }


class EventRegistrationForm(forms.ModelForm):
    class Meta:
        model = EventRegistration
        fields = []


class ResourceBookingForm(forms.ModelForm):
    class Meta:
        model = ResourceBooking
        fields = ['start_date', 'end_date', 'purpose']
        widgets = {
            'start_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'purpose': forms.Textarea(attrs={'rows': 3}),
        }


class TrainingProgramForm(forms.ModelForm):
    class Meta:
        model = TrainingProgram
        fields = ['title', 'description', 'start_date', 'end_date', 'max_participants', 'prerequisites', 'materials_url']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 4}),
            'prerequisites': forms.Textarea(attrs={'rows': 3}),
        }


class TrainingEnrollmentForm(forms.ModelForm):
    class Meta:
        model = TrainingEnrollment
        fields = []


class CTFCompetitionForm(forms.ModelForm):
    class Meta:
        model = CTFCompetition
        fields = ['title', 'description', 'competition_type', 'start_date', 'end_date', 'registration_deadline',
                  'max_participants', 'teams_allowed', 'max_team_size', 'entry_fee', 'total_prize_pool',
                  'first_place_prize', 'second_place_prize', 'third_place_prize', 'rules', 'format_details', 'requirements']
        widgets = {
            'start_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'end_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'registration_deadline': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'description': forms.Textarea(attrs={'rows': 4}),
            'rules': forms.Textarea(attrs={'rows': 6}),
            'format_details': forms.Textarea(attrs={'rows': 4}),
            'requirements': forms.Textarea(attrs={'rows': 3}),
        }


class CTFChallengeForm(forms.ModelForm):
    class Meta:
        model = CTFChallenge
        fields = ['title', 'description', 'challenge_type', 'difficulty', 'points', 'flag', 'hints', 'files', 'max_attempts']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'hints': forms.Textarea(attrs={'rows': 3}),
        }


class CTFSubmissionForm(forms.ModelForm):
    class Meta:
        model = CTFSubmission
        fields = ['submitted_flag']


class ForumTopicForm(forms.ModelForm):
    class Meta:
        model = ForumTopic
        fields = ['category', 'title', 'content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 6}),
        }


class ForumReplyForm(forms.ModelForm):
    class Meta:
        model = ForumReply
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 4}),
        }


class BlogPostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = ['title', 'content', 'excerpt', 'featured_image', 'tags', 'status']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 10}),
            'excerpt': forms.Textarea(attrs={'rows': 3}),
        }


class BlogCommentForm(forms.ModelForm):
    class Meta:
        model = BlogComment
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 4}),
        }




class FinancialTransactionForm(forms.ModelForm):
    class Meta:
        model = FinancialTransaction
        fields = ['title', 'description', 'amount', 'transaction_type', 'date', 'member', 'event', 'receipt']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class ResearchProjectForm(forms.ModelForm):
    class Meta:
        model = ResearchProject
        fields = ['title', 'description', 'status', 'start_date', 'end_date', 'budget', 'funding_source', 'deliverables', 'team_members']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 4}),
            'deliverables': forms.Textarea(attrs={'rows': 3}),
        }


class PartnershipForm(forms.ModelForm):
    class Meta:
        model = Partnership
        fields = ['name', 'organization_type', 'contact_person', 'email', 'phone', 'website', 'partnership_details', 'start_date', 'end_date']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'partnership_details': forms.Textarea(attrs={'rows': 4}),
        }


class AwarenessCampaignForm(forms.ModelForm):
    class Meta:
        model = AwarenessCampaign
        fields = ['title', 'description', 'start_date', 'end_date', 'target_audience', 'goals', 'budget', 'coordinator']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
            'end_date': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 4}),
            'goals': forms.Textarea(attrs={'rows': 3}),
        }


class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ['title', 'description', 'document_type', 'file', 'is_public', 'tags']


class NotificationForm(forms.ModelForm):
    class Meta:
        model = Notification
        fields = ['title', 'message', 'notification_type', 'recipient']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4}),
        }


class UserContentForm(forms.ModelForm):
    class Meta:
        model = UserContent
        fields = ['title', 'description', 'content', 'content_type', 'tags', 'file', 'is_public']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'content': forms.Textarea(attrs={'rows': 10, 'class': 'form-control'}),
            'content_type': forms.Select(attrs={'class': 'form-control'}),
            'tags': forms.TextInput(attrs={'class': 'form-control'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
            'is_public': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }