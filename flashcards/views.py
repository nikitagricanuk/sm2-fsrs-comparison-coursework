from django.shortcuts import get_object_or_404
from rest_framework import viewsets, permissions, mixins
from rest_framework.decorators import action

from flashcards.models import Deck, Flashcard, Discipline
from flashcards.serialisers import DeckSerializer, FlashcardSerializer, DisciplineSerializer


# Create your views here.
class FlashcardViewSet(viewsets.ModelViewSet):
    serializer_class = FlashcardSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        deck = get_object_or_404(Deck, pk=self.kwargs["deck_pk"])
        return deck.flashcards.order_by("-created_at")

    def perform_create(self, serializer):
        deck = get_object_or_404(Deck, pk=self.kwargs["deck_pk"])
        serializer.save(deck=deck)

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