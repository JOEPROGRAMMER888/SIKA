from django.conf import settings
from django.shortcuts import redirect
from django.utils.http import urlencode

OPEN_EXACT = ("/",)
OPEN_PREFIXES = (
    "/admin/", "/api/", "/static/", "/media/",
    "/login/", "/apply/", "/register/", "/password-reset/", "/reset/", "/lang/",
    "/privacy/", "/safeguarding/",
    "/donate/mpesa-callback/",
)


class LoginRequiredMiddleware:
    """Anyone not logged in only sees the front page (login), sign-up and password reset."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        open_donate = settings.PUBLIC_DONATIONS and path.startswith("/donate/")
        if (not request.user.is_authenticated and path not in OPEN_EXACT
                and not path.startswith(OPEN_PREFIXES) and not open_donate):
            return redirect("/?" + urlencode({"next": request.get_full_path()}))
        return self.get_response(request)
