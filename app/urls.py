"""
URL configuration for app project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from rest_framework import routers
from rest_framework_nested import routers as nrt

from flashcards import views
from flashcards.views import DeckViewSet, FlashcardViewSet, DisciplineViewSet, DisciplineDeckViewSet, GroupViewSet, \
    ReviewViewSet, ProfileViewSet

router = routers.DefaultRouter()
router.register(r"decks", DeckViewSet)
router.register(r"disciplines", DisciplineViewSet)
router.register(r"flashcards", ReviewViewSet, basename="flashcards")
decks_router = nrt.NestedSimpleRouter(router, r"disciplines", lookup="discipline")
decks_router.register(r"decks", DisciplineDeckViewSet, basename="discipline-decks")
decks_router.register(r"tests", views.TestViewSet, basename="discipline-tests")
questions_router = nrt.NestedSimpleRouter(decks_router, r"tests", lookup="test")
questions_router.register(r"questions", views.TestQuestionViewSet, basename="test-questions")
flashcards_router = nrt.NestedSimpleRouter(router, r"decks", lookup="deck")
flashcards_router.register(r"flashcards", FlashcardViewSet, basename="flashcards")
router.register(r"groups", GroupViewSet)
router.register(r"profile", ProfileViewSet, basename="profile")
router.register(r"profiles", views.TeacherProfileViewSet, basename="profiles")
router.register(r"review-logs", views.ReviewLogViewSet, basename="review-logs")
# /decks/{id}/flashcards/
urlpatterns = [
                  path("api/", include(router.urls)),
                  path("api/", include(decks_router.urls)),
                  path("api/", include(questions_router.urls)),
                  path("api/", include(flashcards_router.urls)),
                  path('admin/', admin.site.urls),
                  path("schema/", SpectacularAPIView.as_view(), name="schema"),
                  path("docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
                  path("redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
              ] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


def not_found(request, exception=None):
    return JsonResponse({"detail": "Not found."}, status=404)


handler404 = not_found
handler500 = "rest_framework.exceptions.server_error"  # DRF ships this one
handler400 = "rest_framework.exceptions.bad_request"  # and this one
