from django_filters import rest_framework as filters

from .models import Deck, Flashcard


class DeckFilter(filters.FilterSet):
    title = filters.CharFilter(field_name="title", lookup_expr="icontains")

    class Meta:
        model = Deck
        fields = ["discipline"]

class FlashcardFilter(filters.FilterSet):
    front = filters.CharFilter(field_name="front", lookup_expr="icontains")
    back = filters.CharFilter(field_name="back", lookup_expr="icontains")
    createdFrom = filters.DateFilter(
        field_name="created_at", lookup_expr="date__gte"
    )
    createdTo = filters.DateFilter(
        field_name="created_at", lookup_expr="date__lte"
    )

    class Meta:
        model = Flashcard
        fields = []