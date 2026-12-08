import io
import profile
from datetime import time, datetime, timedelta

import pyotp
from django.db import transaction
from django.db.models import Count, Avg, F, Min, Q, Max
from openpyxl import Workbook
from django.db.models.functions import Length
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from fsrs import Scheduler as FSRSScheduler, Rating
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from sm_2 import Scheduler as SM2Scheduler
from rest_framework import viewsets, permissions, mixins, serializers, request
from rest_framework.decorators import action
from rest_framework.response import Response

from flashcards.filters import DeckFilter, FlashcardFilter, DisciplineFilter, GroupFilter, ProfileFilter, \
    ReviewLogFilter, TestFilter
from flashcards.models import Answer, Deck, Flashcard, Discipline, Group, Profile, ReviewLog, Test, Question
from flashcards.permissions import TotpRequired
from flashcards.serialisers import DeckSerializer, FlashcardSerializer, DisciplineSerializer, ReviewSerializer, \
    GroupSerializer, ProfileSerializer, ReviewLogSerializer, TestSerializer, TestQuestionSerializer

from django.contrib.auth import authenticate
from django.contrib.auth import login as django_login
from django.contrib.auth import logout as django_logout
from django.contrib.auth.models import User

class IsTeacher(permissions.BasePermission):
    def has_permission(self, request, view):
        profile = getattr(request.user, "profile", None)
        return profile is not None and profile.role == Profile.Role.teacher

class IsSuperuser(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_superuser

class TeacherProfileViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Profile.objects.order_by("pk")
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated, IsTeacher | IsSuperuser, TotpRequired]
    filter_backends = [DjangoFilterBackend]
    filterset_class = ProfileFilter

    def get_permissions(self):
        if self.action in ("list", "retrieve", "avatars"):
            return [IsAuthenticated()]

        return super().get_permissions()

    @action(detail=True, methods=["get"], url_path="avatars")
    def avatars(self, request, pk=None):
        return avatar_history_response(self.get_object(), request.user)

def avatar_history_response(profile, user):
    photos = profile.avatars.order_by("-uploaded_at", "-pk")

    return Response({
        "profile": ProfileSerializer(profile).data,
        "avatars": [
            {
                "id": photo.pk,
                "src": photo.image.url,
                "uploaded_at": photo.uploaded_at,
                "is_current": photo.pk == profile.current_avatar_id,
            }
            for photo in photos
        ],
        "stats": photos.aggregate(
            count=Count("pk"),
            firstUploaded=Min("uploaded_at"),
            lastUploaded=Max("uploaded_at"),
        ),
        "can_edit": profile.user_id == user.pk,
    })

class ProfileViewSet(viewsets.GenericViewSet):
    queryset = User.objects.all()

    @action(detail=False, url_path="me", methods=["GET"])
    def me(self, request, *args, **kwargs):
        data = {
            "is_authenticated": request.user.is_authenticated,
        }
        if request.user.is_authenticated:
            avatar = request.user.profile.current_avatar
            data["avatar_url"] = avatar.image.url if avatar else None
            data.update({
                "username": request.user.username,
                "id": request.user.id,
                "role": request.user.profile.role,
                "is_superuser": request.user.is_superuser,
            })
        return Response(data)

    @action(detail=False, url_path="login", methods=["POST"])
    def login(self, request, *args, **kwargs):
        user = authenticate(request,
                            username=request.data.get("username"),
                            password=request.data.get("password"))
        if user:
            django_login(request, user)
            return Response({"success": True})
        return Response({"success": False}, status=403)

    @action(detail=False, url_path="logout", methods=["POST"])
    def logout(self, request, *args, **kwargs):
        django_logout(request)
        return Response({})

    @action(
        detail=False,
        methods=["put"],
        url_path=r"avatars/(?P<avatar_id>\d+)/use",
        permission_classes=[permissions.IsAuthenticated, TotpRequired],
    )
    def use_avatar(self, request, avatar_id):
        profile = request.user.profile
        profile.current_avatar = get_object_or_404(profile.avatars.all(), pk=avatar_id)
        profile.save(update_fields=["current_avatar"])
        return Response(status=204)

    @action(
        detail=False,
        methods=["delete"],
        url_path=r"avatars/(?P<avatar_id>\d+)",
        permission_classes=[permissions.IsAuthenticated, TotpRequired],
    )
    def delete_avatar(self, request, avatar_id):
        photo = get_object_or_404(request.user.profile.avatars.all(), pk=avatar_id)
        image = photo.image
        photo.delete()
        transaction.on_commit(lambda: image.delete(save=False))
        return Response(status=204)

    @action(
        detail=False,
        methods=["put"],
        url_path="update-avatar",
        permission_classes=[permissions.IsAuthenticated, TotpRequired],
    )
    def update_avatar(self, request):
        serializer = ProfileSerializer(data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)

        image = serializer.validated_data.get("profile_image")
        if image is None:
            raise ValidationError({"profile_image": "Choose an image to upload."})

        avatar = request.user.profile.set_avatar(image)
        return Response({"avatar_url": avatar.image.url})

    @action(detail=False, methods=["get"], url_path="avatars", permission_classes=[permissions.IsAuthenticated])
    def avatars(self, request):
        return avatar_history_response(request.user.profile, request.user)

    @action(detail=False, url_path="refresh-totp", methods=['POST'])
    def refresh_totp(self, request, *args, **kwargs):
        random_str = pyotp.random_base32()
        self.request.user.profile.totp_key = random_str
        self.request.user.profile.save()

        k = pyotp.totp.TOTP(self.request.user.profile.totp_key)

        url = k.provisioning_uri(name=self.request.user.username, issuer_name="Система отмечания")
        return Response({
            "url": url,
            "secret": self.request.user.profile.totp_key,
        })

    @action(detail=False, url_path="validate-totp", methods=["POST"])
    def validate_totp(self, request, *args, **kwargs):
        class InnerSerializer(serializers.Serializer):
            key = serializers.CharField()

        serializer = InnerSerializer(data=self.request.data)
        serializer.is_valid()

        k = pyotp.totp.TOTP(self.request.user.profile.totp_key)

        if k.verify(serializer.validated_data['key']):
            request.session["totp_activated"] = True
            request.session['totp_timeout'] = (timezone.now() + timedelta(seconds=30)).timestamp()
            return Response({'status': 'ok'})

        request.session["totp_activated"] = False
        return Response({'status': 'restricted'})

RATING_MAP = {
        "again": Rating.Again,
        "hard": Rating.Hard,
        "good": Rating.Good,
        "easy": Rating.Easy,
    }

# SM-2 uses a 0-5 quality scale; <3 is a lapse
SM2_QUALITY = {Rating.Again: 1, Rating.Hard: 3, Rating.Good: 4, Rating.Easy: 5}

# CRUD on cards
class FlashcardViewSet(viewsets.ModelViewSet):
    serializer_class = FlashcardSerializer
    permission_classes = [permissions.IsAuthenticated, TotpRequired]
    filter_backends = [DjangoFilterBackend]
    filterset_class = FlashcardFilter

    def get_permissions(self):
        if self.action in ("list", "retrieve", "get_random", "export"):
            return [IsAuthenticated()]

        return super().get_permissions()

    def get_queryset(self):
        deck = get_object_or_404(Deck, pk=self.kwargs["deck_pk"])
        return deck.flashcards.order_by("-created_at")

    def perform_create(self, serializer):
        deck = get_object_or_404(Deck, pk=self.kwargs["deck_pk"])
        serializer.save(deck=deck)

    @action(detail=False, methods=["get"], url_path="get-random")
    def get_random(self, request, deck_pk=None):
        deck = get_object_or_404(Deck, pk=deck_pk)
        use_fsrs = request.user.profile.srs == Profile.UseSRS.fsrs
        now = timezone.now()

        for flashcard in deck.flashcards.order_by("?").iterator():
            if use_fsrs:
                is_due = not flashcard.card_data_fsrs or flashcard.get_fsrs_card().due <= now
            else:
                is_due = not flashcard.card_data_sm2 or flashcard.get_sm2_card().due <= now

            if is_due:
                return Response(FlashcardSerializer(flashcard).data)

        return Response(status=204)

    @action(detail=False, methods=["get"], url_path="export")
    def export(self, request, deck_pk=None):
        deck = get_object_or_404(Deck, pk=deck_pk)
        queryset = deck.flashcards.order_by("-created_at")
        queryset = self.filter_queryset(queryset)

        wb = Workbook()
        ws = wb.active
        ws.title = "Flashcards"
        ws.append(["ID", "Front", "Back", "Created At"])
        for card in queryset.iterator():
            ws.append([card.id, card.front, card.back, card.created_at.isoformat()])
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return FileResponse(buffer, as_attachment=True, filename=f"deck_{deck_pk}_flashcards.xlsx")

class ReviewViewSet(viewsets.GenericViewSet):
    queryset = Flashcard.objects.all()
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=True, methods=["post"], url_path="review")
    def review(self, request, pk=None):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        rating = RATING_MAP[serializer.validated_data["rating"]]

        flashcard = self.get_object()

        if request.user.profile.srs == Profile.UseSRS.fsrs:
            card = flashcard.get_fsrs_card()
            card, review_log = FSRSScheduler().review_card(card, rating)
            flashcard.set_fsrs_card(card)
        else:
            card = flashcard.get_sm2_card()
            card, review_log = SM2Scheduler.review_card(card, SM2_QUALITY[rating])
            flashcard.set_sm2_card(card)
        ReviewLog.objects.create(
            card=flashcard,
            user=request.user,
            algorithm=request.user.profile.srs,
            rating=rating.value,
            log_data=review_log.to_dict(),
        )
        flashcard.save()
        return Response(status=204)

class ReviewLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ReviewLogSerializer
    permission_classes = [permissions.IsAuthenticated, IsTeacher | IsSuperuser]
    queryset = ReviewLog.objects.order_by("-reviewed_at", "-pk")
    filter_backends = [DjangoFilterBackend]
    filterset_class = ReviewLogFilter

# no create here, delegated to disciplines
class DeckViewSet(mixins.ListModelMixin,
                  mixins.RetrieveModelMixin,
                  mixins.UpdateModelMixin,
                  mixins.DestroyModelMixin,
                  viewsets.GenericViewSet):
    queryset = Deck.objects.all()
    serializer_class = DeckSerializer
    permission_classes = [permissions.IsAuthenticated, TotpRequired]

    filter_backends = [DjangoFilterBackend]
    filterset_class = DeckFilter

    def get_permissions(self):
        if self.action in ("list", "stats", "by-discipline", "owners"):
            return [IsAuthenticated()]

        return super().get_permissions()

    @action(detail=True, methods=["get"], url_path="stats", permission_classes=[permissions.IsAuthenticated, IsTeacher | IsSuperuser])
    def deck_stats(self, request, pk=None):
        deck = self.get_object()

        review_stats = ReviewLog.objects.filter(
            card__deck=deck,
            user__profile__role=Profile.Role.student,
        ).aggregate(
            reviews=Count("pk"),
            students=Count("user_id", distinct=True),
            reviewedCards=Count("card_id", distinct=True),
        )
        return Response(review_stats)

    @action(detail=False, methods=["get"], url_path="by-discipline", permission_classes=[permissions.IsAuthenticated, IsTeacher | IsSuperuser])
    def by_discipline(self, request):
        decks = self.filter_queryset(self.get_queryset())
        rows = (
            decks.order_by()
            .values("discipline_id", "discipline__name")
            .annotate(n=Count("pk"))
            .order_by("-n", "discipline_id")
        )
        return Response([
            {"id": row["discipline_id"], "name": row["discipline__name"], "n": row["n"]}
            for row in rows
        ])

    @action(detail=False, methods=["get"], url_path="owners", permission_classes=[permissions.IsAuthenticated, IsSuperuser])
    def owners(self, request):
        return Response(list(User.objects.order_by("username").values("id", "username")))

class TestViewSet(viewsets.ModelViewSet):
    serializer_class = TestSerializer
    permission_classes = [permissions.IsAuthenticated, TotpRequired]
    filter_backends = [DjangoFilterBackend]
    filterset_class = TestFilter

    def get_permissions(self):
        if self.action in ("list", "get_questions", "performance"):
            return [IsAuthenticated()]

        return super().get_permissions()

    def get_queryset(self):
        discipline = get_object_or_404(Discipline, pk=self.kwargs["discipline_pk"])
        return discipline.tests.order_by("-created_at")

    def perform_create(self, serializer):
        discipline = get_object_or_404(Discipline, pk=self.kwargs["discipline_pk"])
        serializer.save(discipline=discipline)

    @action(detail=True, methods=["get"], url_path="get-questions", permission_classes=[permissions.IsAuthenticated])
    def get_questions(self, request, discipline_pk=None, pk=None):
        test = get_object_or_404(Test, pk=pk, discipline_id=discipline_pk)
        questions = test.questions.order_by("id").prefetch_related("answers")
        return Response({
            "test": TestSerializer(test).data,
            "questions": [
                {
                    "id": question.pk,
                    "question_text": question.text,
                    "options": [
                        {"value": answer.pk, "label": answer.text}
                        for answer in question.answers.all()
                    ],
                }
                for question in questions
            ]
        })

    @action(detail=True, methods=["post"], url_path="submit", permission_classes=[permissions.IsAuthenticated])
    def submit(self, request, discipline_pk=None, pk=None):
        test = get_object_or_404(Test, pk=pk, discipline_id=discipline_pk)
        answers = request.data.get("answers", [])

        selected_options = {answer.get("question_id"): answer.get("selected_option") for answer in answers}
        correct_options = (Answer.objects.filter(question__test=test, is_correct=True)
                           .values_list("question_id", "pk"))
        score = sum(selected_options.get(question_id) == option_id for question_id, option_id in correct_options)
        total = test.questions.count()
        test.attempts.create(user=request.user, correct_count=score, question_count=total)

        return Response({
            "test": TestSerializer(test).data,
            "score": score,
            "total": total,
            "percentage": (score / total * 100) if total > 0 else 0
        })

    @action(detail=True, methods=["get"], permission_classes=[permissions.IsAuthenticated, IsTeacher | IsSuperuser])
    def performance(self, request, discipline_pk=None, pk=None):
        test = get_object_or_404(Test.objects.select_related("discipline"), pk=pk, discipline_id=discipline_pk)
        if not request.user.is_superuser and test.discipline.teacher_id != request.user.pk:
            raise PermissionDenied()

        reviews = Q(
            user__reviewlog__card__deck__discipline_id=discipline_pk,
            user__reviewlog__reviewed_at__lte=F("submitted_at"),
        )
        attempts = test.attempts.select_related("user").annotate(
            cards_reviewed=Count("user__reviewlog__card_id", filter=reviews, distinct=True),
            review_count=Count("user__reviewlog", filter=reviews),
        ).order_by("-submitted_at", "-pk")
        return Response({
            "test": TestSerializer(test).data,
            "attempts": [
                {
                    "id": attempt.pk,
                    "studentName": attempt.user.username,
                    "submitted_at": attempt.submitted_at,
                    "correct_count": attempt.correct_count,
                    "question_count": attempt.question_count,
                    "passed": attempt.passed,
                    "flashcardStats": {"cardsReviewed": attempt.cards_reviewed, "reviewCount": attempt.review_count},
                }
                for attempt in attempts
            ],
        })

class TestQuestionViewSet(viewsets.ModelViewSet):
    serializer_class = TestQuestionSerializer
    permission_classes = [permissions.IsAuthenticated, IsTeacher | IsSuperuser]
    pagination_class = None

    def get_test(self):
        test = get_object_or_404(
            Test.objects.select_related("discipline"),
            pk=self.kwargs["test_pk"], discipline_id=self.kwargs["discipline_pk"],
        )
        user = self.request.user
        if not user.is_superuser and test.discipline.teacher_id != user.pk:
            raise PermissionDenied()
        return test

    def get_queryset(self):
        return self.get_test().questions.order_by("pk")

    def perform_create(self, serializer):
        serializer.save(test=self.get_test())

# instead we create decks here
class DisciplineDeckViewSet(mixins.ListModelMixin,
                            mixins.CreateModelMixin,
                            viewsets.GenericViewSet):
    serializer_class = DeckSerializer
    permission_classes = [permissions.IsAuthenticated, TotpRequired]

    def get_permissions(self):
        if self.action in ["list"]:
            return [IsAuthenticated()]

        return super().get_permissions()

    def get_queryset(self):
        discipline = get_object_or_404(Discipline, pk=self.kwargs["discipline_pk"])
        return discipline.decks.order_by("-created_at")

    def perform_create(self, serializer):
        discipline = get_object_or_404(Discipline, pk=self.kwargs["discipline_pk"])
        serializer.save(discipline=discipline)


class DisciplineViewSet(viewsets.ModelViewSet):
    queryset = Discipline.objects.all()
    serializer_class = DisciplineSerializer
    permission_classes = [permissions.IsAuthenticated, TotpRequired]

    filter_backends = [DjangoFilterBackend]
    filterset_class = DisciplineFilter

    def get_permissions(self):
        if self.action in ["list"]:
            return [IsAuthenticated()]

        return super().get_permissions()

    def perform_create(self, serializer):
            serializer.save(teacher=self.request.user)


class GroupViewSet(viewsets.ModelViewSet):
    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    permission_classes = [permissions.IsAuthenticated, TotpRequired]
    filter_backends = [DjangoFilterBackend]
    filterset_class = GroupFilter

    def get_permissions(self):
        if self.action in ("list"):
            return [IsAuthenticated()]

        return super().get_permissions()
