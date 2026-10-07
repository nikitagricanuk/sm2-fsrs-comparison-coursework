from rest_framework import serializers

from flashcards.models import Deck, Group, Discipline, Flashcard, Profile


class DeckSerializer(serializers.ModelSerializer):
    class Meta:
        model = Deck
        fields = ["id", "title", "description", "discipline", "created_at"]
        read_only_fields = ["discipline", "created_at"]

class FlashcardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Flashcard
        fields = ["id", "front", "back", "deck", "created_at"]
        read_only_fields = ["deck", "created_at"]

class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ["id", "name", "year", "created_at"]

class DisciplineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Discipline
        fields = ["id", "name", "description", "teacher", "groups", "created_at"]
        read_only_fields = ["created_at"]

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ["id", "username", "email", "first_name", "last_name", "created_at"]
        read_only_fields = ["created_at"]

class ReviewSerializer(serializers.Serializer):
    rating = serializers.ChoiceField(choices=["again", "hard", "good", "easy"])