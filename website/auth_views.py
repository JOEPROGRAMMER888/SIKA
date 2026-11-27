from django.contrib.auth import views as auth_views
from django.core.cache import cache
from django.shortcuts import redirect


class ThrottledReset(auth_views.PasswordResetView):
    def post(self, request, *args, **kwargs):
        key = "pwreset:" + request.META.get("REMOTE_ADDR", "")
        n = cache.get(key, 0)
        if n >= 5:
            return redirect("password_reset_done")
        cache.set(key, n + 1, 3600)
        return super().post(request, *args, **kwargs)
