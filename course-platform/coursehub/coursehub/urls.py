"""URL configuration for coursehub project."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from emails.views import (
    email_token_login_view,
    logout_btn_hx_view,
    verify_email_token_view,
)

from . import views

urlpatterns = [
    path("", views.home_view, name="home"),
    path("login/", views.login_logout_template_view, name="login_page"),
    path("logout/", views.login_logout_template_view, name="logout_page"),
    path("hx/login/", email_token_login_view, name="email_token_login"),
    path("hx/logout/", logout_btn_hx_view, name="logout"),
    path("verify/<uuid:token>/", verify_email_token_view, name="verify_email_token"),
    path("courses/", include("courses.urls")),
    path("admin/", admin.site.urls),
]

if settings.DEBUG:
    # Local development only: serve uploaded media and enable auto browser reload
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += [path("__reload__/", include("django_browser_reload.urls"))]
