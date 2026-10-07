from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from fsrs import Scheduler, Rating
from rest_framework import viewsets, permissions, mixins
from rest_framework.decorators import action
from rest_framework.response import Response

from flashcards.models import Deck, Flashcard, Discipline, Group
from flashcards.serialisers import DeckSerializer, FlashcardSerializer, DisciplineSerializer, ReviewSerializer, \
    GroupSerializer

RATING_MAP = {
        "again": Rating.Again,
        "hard": Rating.Hard,
        "good": Rating.Good,
        "easy": Rating.Easy,
    }

# CRUD on cards
class FlashcardViewSet(viewsets.ModelViewSet):
    serializer_class = FlashcardSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        deck = get_object_or_404(Deck, pk=self.kwargs["deck_pk"])
        return deck.flashcards.order_by("-created_at")

    def perform_create(self, serializer):
        deck = get_object_or_404(Deck, pk=self.kwargs["deck_pk"])
        serializer.save(deck=deck)

class ReviewViewSet(viewsets.GenericViewSet):
    serializer_class = FlashcardSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=["get"], url_path="get-random")
    def get_random(self, request, deck_pk=None):
        deck = get_object_or_404(Deck, pk=deck_pk)
        flashcard = deck.flashcards.order_by("?").first()  # TODO: "due" filtering
        if flashcard is None:
            return Response(status=204)  # empty deck
        return Response(FlashcardSerializer(flashcard).data)

    @extend_schema(request=ReviewSerializer, responses={204: None})
    @action(detail=False, methods=["post"], url_path="review")
    def review(self, request, card_pk=None):
        serializer = ReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)  # returns 400 on a bad value
        rating = RATING_MAP[serializer.validated_data["rating"]]

        flashcard = get_object_or_404(Flashcard, pk=card_pk)
        if flashcard is None:
            return Response(status=204)
        card = flashcard.get_fsrs_card()
        card, review_log = Scheduler().review_card(card, rating)
        flashcard.set_fsrs_card(card)
        flashcard.save()
        return Response(status=204)


# no create here, delegated to disciplines
class DeckViewSet(mixins.RetrieveModelMixin,
                  mixins.UpdateModelMixin,
                  mixins.DestroyModelMixin,
                  viewsets.GenericViewSet):
    queryset = Deck.objects.all()
    serializer_class = DeckSerializer
    permission_classes = [permissions.IsAuthenticated]

# instead we create decks here
class DisciplineDeckViewSet(mixins.ListModelMixin,
                            mixins.CreateModelMixin,
                            viewsets.GenericViewSet):
    serializer_class = DeckSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        discipline = get_object_or_404(Discipline, pk=self.kwargs["discipline_pk"])
        return discipline.decks.order_by("-created_at")

    def perform_create(self, serializer):
        discipline = get_object_or_404(Discipline, pk=self.kwargs["discipline_pk"])
        serializer.save(discipline=discipline)

class DisciplineViewSet(viewsets.ModelViewSet):
    queryset = Discipline.objects.all()
    serializer_class = DisciplineSerializer
    permission_classes = [permissions.IsAuthenticated]

class GroupViewSet(viewsets.ModelViewSet):
    queryset = Group.objects.all()
    serializer_class = GroupSerializer
    permission_classes = [permissions.IsAuthenticated]