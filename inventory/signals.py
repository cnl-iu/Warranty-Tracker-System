from django.contrib.auth.signals import user_logged_in
from django.contrib.sessions.models import Session
from django.dispatch import receiver

@receiver(user_logged_in)
def force_logout_other_sessions(sender, request, user, **kwargs):
    """
    When a user logs in, immediately delete all their other sessions
    and keep only the current one active.
    """
    current_session_key = request.session.session_key

    for session in Session.objects.all():
        data = session.get_decoded()
        if data.get("_auth_user_id") == str(user.id):
            if session.session_key != current_session_key:
                # ✅ Instead of just flagging, delete other sessions instantly
                session.delete()
