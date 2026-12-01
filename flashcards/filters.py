from django_filters import rest_framework as filters

from .models import Deck, Flashcard, Discipline, Group, Profile, ReviewLog, Test


class DeckFilter(filters.FilterSet):
    owner = filters.NumberFilter(field_name="discipline__teacher")
    title = filters.CharFilter(field_name="title", lookup_expr="icontains")
    description = filters.CharFilter(field_name="description", lookup_expr="icontains")
    createdFrom = filters.DateFilter(field_name="created_at", lookup_expr="date__gte")
    createdTo = filters.DateFilter(field_name="created_at", lookup_expr="date__lte")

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

class DisciplineFilter(filters.FilterSet):
    owner = filters.NumberFilter(field_name="teacher")
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    description = filters.CharFilter(field_name="description", lookup_expr="icontains")
    teacher = filters.CharFilter(field_name="teacher__username", lookup_expr="icontains")
    group = filters.NumberFilter(field_name="groups")
    createdFrom = filters.DateFilter(field_name="created_at", lookup_expr="date__gte")
    createdTo = filters.DateFilter(field_name="created_at", lookup_expr="date__lte")

    class Meta:
        model = Discipline
        fields = []

class GroupFilter(filters.FilterSet):
    owner = filters.NumberFilter(field_name="disciplines__teacher", distinct=True)
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    createdFrom = filters.DateFilter(field_name="created_at", lookup_expr="date__gte")
    createdTo = filters.DateFilter(field_name="created_at", lookup_expr="date__lte")

    class Meta:
        model = Group
        fields = ["year"]

class ProfileFilter(filters.FilterSet):
    owner = filters.NumberFilter(field_name="user")
    avatar = filters.BooleanFilter(
        field_name="current_avatar", lookup_expr="isnull", exclude=True, # exclude=True makes avatar=true mean has an avatar
    )

    class Meta:
        model = Profile
        fields = ["id", "user", "role", "srs"]

class ReviewLogFilter(filters.FilterSet):
    owner = filters.NumberFilter(field_name="user")
    # The frontend uses "from", which is a Python keyword.
    locals()["from"] = filters.DateTimeFilter(field_name="reviewed_at", lookup_expr="gte")
    to = filters.DateTimeFilter(field_name="reviewed_at", lookup_expr="lte")
    logData = filters.CharFilter(field_name="log_data", lookup_expr="icontains")

    class Meta:
        model = ReviewLog
        fields = ["id", "card", "user", "algorithm", "rating"]

class TestFilter(filters.FilterSet):
    owner = filters.NumberFilter(field_name="user")
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    description = filters.CharFilter(field_name="description", lookup_expr="icontains")
    createdFrom = filters.DateFilter(field_name="created_at", lookup_expr="date__gte")
    createdTo = filters.DateFilter(field_name="created_at", lookup_expr="date__lte")

    class Meta:
        model = Test
        fields = ["id", "name", "description", "discipline"]