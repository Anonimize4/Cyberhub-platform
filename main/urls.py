from django.urls import path
from . import views

urlpatterns = [
    # Public pages
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),

    # Authentication
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # Member pages
    path('activities/', views.activities, name='activities'),
    path('event/<int:event_id>/', views.event_detail, name='event_detail'),
    path('event/<int:event_id>/register/', views.register_for_event, name='register_for_event'),
    path('membership/', views.membership, name='membership'),
    path('member/<int:member_id>/', views.member_profile, name='member_profile'),
    path('profile/', views.profile, name='profile'),
    path('resources/', views.resources, name='resources'),
    path('resource/<int:resource_id>/book/', views.book_resource, name='book_resource'),
    path('training/', views.training_programs, name='training_programs'),
    path('training/<int:program_id>/enroll/', views.enroll_training, name='enroll_training'),
    path('ctf/', views.ctf_competitions, name='ctf_competitions'),
    path('ctf/<int:competition_id>/', views.ctf_competition_detail, name='ctf_competition_detail'),
    path('ctf/<int:competition_id>/register/', views.register_for_ctf, name='register_for_ctf'),
    path('ctf/<int:competition_id>/challenges/', views.ctf_challenges, name='ctf_challenges'),
    path('ctf/challenge/<int:challenge_id>/', views.ctf_challenge_detail, name='ctf_challenge_detail'),
    path('ctf/<int:competition_id>/leaderboard/', views.ctf_leaderboard, name='ctf_leaderboard'),
    path('research/', views.research_projects, name='research_projects'),
    path('partnerships/', views.partnerships, name='partnerships'),
    path('campaigns/', views.awareness_campaigns, name='awareness_campaigns'),
    path('documents/', views.documents, name='documents'),
    path('notifications/', views.notifications, name='notifications'),

    # Admin pages
    path('manage/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('manage/members/', views.manage_members, name='manage_members'),
    path('manage/member/<int:member_id>/approve/', views.approve_member, name='approve_member'),
    path('manage/member/<int:member_id>/reject/', views.reject_member, name='reject_member'),
    path('manage/member/<int:member_id>/delete/', views.delete_member, name='delete_member'),
    path('manage/users/', views.manage_users, name='manage_users'),
    path('manage/user/<int:user_id>/delete/', views.delete_user, name='delete_user'),
    path('manage/announcement/send/', views.send_announcement, name='send_announcement'),
    path('manage/event/create/', views.create_event, name='create_event'),
    path('manage/finances/', views.manage_finances, name='manage_finances'),
    path('manage/finances/add/', views.add_transaction, name='add_transaction'),

    # Forum pages
    path('forum/', views.forum_home, name='forum_home'),
    path('forum/category/<int:category_id>/', views.forum_category, name='forum_category'),
    path('forum/topic/<int:topic_id>/', views.forum_topic, name='forum_topic'),
    path('forum/topic/create/', views.create_forum_topic, name='create_forum_topic'),

    # Blog pages
    path('blog/', views.blog_home, name='blog_home'),
    path('blog/<slug:slug>/', views.blog_post_detail, name='blog_post_detail'),
    path('blog/create/', views.create_blog_post, name='create_blog_post'),

    # User Content pages
    path('content/', views.user_content_home, name='user_content_home'),
    path('content/create/', views.create_user_content, name='create_user_content'),
    path('content/<int:content_id>/like/', views.like_user_content, name='like_user_content'),
    path('content/<slug:slug>/', views.user_content_detail, name='user_content_detail'),

    # Admin CTF pages
    path('manage/ctf/create/', views.create_ctf_competition, name='create_ctf_competition'),
    path('manage/ctf/<int:competition_id>/challenge/create/', views.create_ctf_challenge, name='create_ctf_challenge'),

    # Admin Forum pages
    path('manage/forum/categories/', views.manage_forum_categories, name='manage_forum_categories'),
    path('manage/forum/category/create/', views.create_forum_category, name='create_forum_category'),
]