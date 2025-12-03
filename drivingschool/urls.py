from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path("admin/", admin.site.urls),
    path("users/", include(("users.urls", "users"), namespace="users")),
    path("schools/", include(("schools.urls", "schools"), namespace="schools")),
    path("courses/", include(("courses.urls", "courses"), namespace="courses")),
    path("vehicles/", include(("vehicles.urls", "vehicles"), namespace="vehicles")),
    path("payments/", include(("payments.urls", "payments"), namespace="payments")),
    path("exams/", include(("exams.urls", "exams"), namespace="exams")),
    path("", include(("dashboard.urls", "dashboard"), namespace="dashboard")),
    # Authentication URLs (login, logout, password reset, etc.)
    path('accounts/', include('django.contrib.auth.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
