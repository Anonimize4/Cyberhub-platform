from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from main.models import (
    Member, CTFCompetition, CTFChallenge, ForumCategory, ForumTopic,
    ForumReply, BlogPost, BlogComment, Event
)
from django.utils import timezone
from datetime import timedelta


class Command(BaseCommand):
    help = 'Populate the database with sample data for demonstration'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')

        # Create admin user if not exists
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@cyburhub.com',
                'first_name': 'System',
                'last_name': 'Administrator',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()

        # Create member for admin
        member, created = Member.objects.get_or_create(
            user=admin_user,
            defaults={
                'membership_type': 'admin',
                'student_id': 'ADMIN001',
                'department': 'Computer Science',
                'year_of_study': 4,
                'phone': '+251911000000',
                'bio': 'System Administrator and Cybersecurity Expert'
            }
        )

        # Create CTF Competition (Upcoming)
        ctf_competition, created = CTFCompetition.objects.get_or_create(
            title='CyberQuest 2025',
            defaults={
                'description': 'Welcome to CyberQuest 2025 - the ultimate cybersecurity challenge! Test your skills across multiple domains including web exploitation, cryptography, forensics, and binary exploitation.',
                'competition_type': 'jeopardy',
                'status': 'upcoming',
                'start_date': timezone.now() + timedelta(days=7),
                'end_date': timezone.now() + timedelta(days=14),
                'registration_deadline': timezone.now() + timedelta(days=5),
                'max_participants': 100,
                'entry_fee': 0,
                'total_prize_pool': 5000,
                'first_place_prize': 2000,
                'second_place_prize': 1500,
                'third_place_prize': 1000,
                'organizer': admin_user,
                'rules': '1. No cheating\n2. Respect other participants\n3. Have fun!',
                'format_details': 'Jeopardy-style CTF with points awarded based on challenge difficulty',
                'requirements': 'Basic knowledge of cybersecurity concepts recommended'
            }
        )

        # Create CTF Challenges
        challenges_data = [
            {
                'title': 'Welcome to Cyburhub',
                'description': 'Find the flag hidden in the website source code.',
                'challenge_type': 'web',
                'difficulty': 'easy',
                'points': 50,
                'flag': 'CYBURHUB{welcome_hacker}',
                'hints': 'Check the HTML source code carefully'
            },
            {
                'title': 'Caesar\'s Secret',
                'description': 'Decrypt this message: "L fdq vdq lv klqghq lq wkh frgh"',
                'challenge_type': 'crypto',
                'difficulty': 'easy',
                'points': 100,
                'flag': 'CYBURHUB{caesar_was_here}',
                'hints': 'This is a classic cipher technique'
            },
            {
                'title': 'Hidden Files',
                'description': 'Find the hidden file containing the flag.',
                'challenge_type': 'forensics',
                'difficulty': 'medium',
                'points': 200,
                'flag': 'CYBURHUB{hidden_in_plain_sight}',
                'hints': 'Use command line tools to find hidden files'
            },
            {
                'title': 'SQL Injection',
                'description': 'Exploit the login form to bypass authentication.',
                'challenge_type': 'web',
                'difficulty': 'medium',
                'points': 300,
                'flag': 'CYBURHUB{sql_injection_master}',
                'hints': 'Try common SQL injection payloads'
            },
            {
                'title': 'RSA Challenge',
                'description': 'Decrypt this RSA encrypted message.',
                'challenge_type': 'crypto',
                'difficulty': 'hard',
                'points': 500,
                'flag': 'CYBURHUB{rsa_cracked}',
                'hints': 'Factor the modulus to find prime factors'
            }
        ]

        for challenge_data in challenges_data:
            challenge, created = CTFChallenge.objects.get_or_create(
                competition=ctf_competition,
                title=challenge_data['title'],
                defaults={
                    'description': challenge_data['description'],
                    'challenge_type': challenge_data['challenge_type'],
                    'difficulty': challenge_data['difficulty'],
                    'points': challenge_data['points'],
                    'flag': challenge_data['flag'],
                    'hints': challenge_data['hints'],
                    'is_active': True
                }
            )

        # Create Forum Categories
        categories_data = [
            {'name': 'General Discussion', 'description': 'General cybersecurity topics and discussions'},
            {'name': 'CTF Strategies', 'description': 'Share your CTF solving techniques and strategies'},
            {'name': 'Learning Resources', 'description': 'Share tutorials, courses, and learning materials'},
            {'name': 'Career Advice', 'description': 'Discuss cybersecurity careers and job opportunities'},
            {'name': 'Tools & Techniques', 'description': 'Discuss cybersecurity tools and methodologies'}
        ]

        for i, cat_data in enumerate(categories_data):
            category, created = ForumCategory.objects.get_or_create(
                name=cat_data['name'],
                defaults={
                    'description': cat_data['description'],
                    'order': i + 1,
                    'is_active': True
                }
            )

            # Create sample topics for each category
            if created:
                topic, _ = ForumTopic.objects.get_or_create(
                    category=category,
                    title=f'Welcome to {cat_data["name"]}',
                    defaults={
                        'content': f'This is the official discussion area for {cat_data["description"].lower()}. Feel free to start discussions, ask questions, and share your knowledge with the community!',
                        'author': admin_user,
                        'is_pinned': True
                    }
                )

        # Create Blog Posts
        blog_posts_data = [
            {
                'title': 'Introduction to Cybersecurity',
                'content': '''# Introduction to Cybersecurity

Cybersecurity is the practice of protecting systems, networks, and programs from digital attacks. These attacks are usually aimed at accessing, changing, or destroying sensitive information, extorting money from users, or interrupting normal business processes.

## Why Cybersecurity Matters

In today's digital world, cybersecurity is more important than ever. With the increasing number of devices connected to the internet and the growing sophistication of cyber attacks, organizations and individuals need to be prepared to defend against these threats.

## Key Concepts

- **Confidentiality**: Ensuring that information is only accessible to authorized users
- **Integrity**: Ensuring that information is accurate and has not been modified
- **Availability**: Ensuring that information and systems are available when needed

## Getting Started

If you're new to cybersecurity, here are some steps you can take:

1. Learn the basics of networking
2. Study common vulnerabilities and attacks
3. Practice with CTF challenges
4. Join cybersecurity communities

Remember, cybersecurity is a continuous learning process. Stay curious and keep practicing!''',
                'excerpt': 'Learn the fundamentals of cybersecurity and why it matters in today\'s digital world.',
                'status': 'published',
                'published_at': timezone.now() - timedelta(days=1)
            },
            {
                'title': 'CTF Competition Guide',
                'content': '''# Complete Guide to CTF Competitions

Capture The Flag (CTF) competitions are cybersecurity challenges that test participants' skills in various areas of information security. This guide will help you get started with CTF competitions.

## What is CTF?

CTF competitions simulate real-world cybersecurity scenarios where participants must find "flags" - hidden pieces of information that prove they've successfully completed challenges.

## Types of CTF Challenges

### Web Exploitation
- SQL Injection
- XSS (Cross-Site Scripting)
- CSRF (Cross-Site Request Forgery)
- Directory Traversal

### Cryptography
- Classical ciphers (Caesar, Vigenère)
- Modern cryptography (RSA, AES)
- Hash functions and password cracking

### Digital Forensics
- File analysis
- Network traffic analysis
- Memory forensics
- Steganography

### Binary Exploitation
- Buffer overflows
- Format string vulnerabilities
- Race conditions

## Tools You'll Need

- Kali Linux or similar penetration testing distribution
- Web browser with developer tools
- Command line tools (grep, strings, file, etc.)
- Programming languages (Python, Bash, etc.)

## Getting Started

1. **Learn the Basics**: Understand networking, web technologies, and programming
2. **Practice Regularly**: Solve challenges on platforms like HackTheBox, TryHackMe
3. **Join Communities**: Participate in forums and Discord servers
4. **Compete**: Join CTF competitions and learn from others

## Tips for Success

- Read challenge descriptions carefully
- Use the right tools for the job
- Document your process
- Learn from your mistakes
- Collaborate with others

Remember, CTF is about learning and having fun. Don't get discouraged by difficult challenges - every expert was once a beginner!''',
                'excerpt': 'Everything you need to know about Capture The Flag competitions and how to get started.',
                'status': 'published',
                'published_at': timezone.now() - timedelta(days=2)
            }
        ]

        for post_data in blog_posts_data:
            post, created = BlogPost.objects.get_or_create(
                title=post_data['title'],
                defaults={
                    'content': post_data['content'],
                    'excerpt': post_data['excerpt'],
                    'author': admin_user,
                    'status': post_data['status'],
                    'published_at': post_data['published_at'],
                    'slug': post_data['title'].lower().replace(' ', '-').replace('\'', '')
                }
            )

        # Create Sample Events
        events_data = [
            {
                'title': 'Monthly Cybersecurity Meetup',
                'description': 'Join us for our monthly cybersecurity meetup where we discuss the latest trends, share knowledge, and network with fellow cybersecurity enthusiasts.',
                'date': timezone.now() + timedelta(days=7),
                'category': 'meeting',
                'location': 'Cyburhub HQ',
                'max_participants': 50
            },
            {
                'title': 'Web Security Workshop',
                'description': 'Learn about common web vulnerabilities and how to prevent them. This hands-on workshop will cover OWASP Top 10 vulnerabilities.',
                'date': timezone.now() + timedelta(days=14),
                'category': 'workshop',
                'location': 'Virtual',
                'virtual_link': 'https://meet.cyburhub.com/websec',
                'max_participants': 30
            }
        ]

        for event_data in events_data:
            event, created = Event.objects.get_or_create(
                title=event_data['title'],
                date=event_data['date'],
                defaults={
                    'description': event_data['description'],
                    'category': event_data['category'],
                    'location': event_data['location'],
                    'virtual_link': event_data.get('virtual_link', ''),
                    'max_participants': event_data.get('max_participants', None),
                    'created_by': admin_user
                }
            )

        self.stdout.write(self.style.SUCCESS('Sample data created successfully!'))
        self.stdout.write('Admin login: admin / admin123')
        self.stdout.write('Platform is ready for use!')