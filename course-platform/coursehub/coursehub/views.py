from django.shortcuts import render

from courses import services as courses_services


def home_view(request, *args, **kwargs):
    """Landing page: hero section + the latest published courses."""
    courses_qs = courses_services.get_publish_courses()
    context = {
        "featured_courses": courses_qs[:3],
        "course_count": courses_qs.count(),
    }
    return render(request, "home.html", context)


def login_logout_template_view(request):
    return render(request, "auth/login-logout.html", {})
