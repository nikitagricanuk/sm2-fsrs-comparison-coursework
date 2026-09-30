from rest_framework import viewsets

from flashcards.models import Flashcard


class FlashcardsViewSet(viewsets.ModelViewSet):
    queryset = Flashcard.objects.all()