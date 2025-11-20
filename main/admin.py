from django.contrib import admin
from .models import (
    Member, Event, Resource, UserContent, BlogPost, ForumCategory,
    ForumTopic, ForumReply, CTFCompetition, CTFChallenge, CTFSubmission
)

admin.site.register(Member)
admin.site.register(Event)
admin.site.register(Resource)
admin.site.register(UserContent)
admin.site.register(BlogPost)
admin.site.register(ForumCategory)
admin.site.register(ForumTopic)
admin.site.register(ForumReply)
admin.site.register(CTFCompetition)
admin.site.register(CTFChallenge)
admin.site.register(CTFSubmission)