def is_admin(request):
    try:
        if request.user.is_authenticated:
            return {
                'is_admin': request.user.is_staff or (hasattr(request.user, 'member') and request.user.member.membership_type == 'admin')
            }
        return {'is_admin': False}
    except Exception:
        return {'is_admin': request.user.is_staff if request.user.is_authenticated else False}
