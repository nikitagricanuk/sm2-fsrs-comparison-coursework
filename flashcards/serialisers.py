from rest_framework import serializers

from flashcards.models import Deck, Group, Discipline, Flashcard, Profile, ReviewLog, Test


class DeckSerializer(serializers.ModelSerializer):
    class Meta:
        model = Deck
        fields = ["id", "title", "description", "discipline", "created_at"]
        read_only_fields = ["discipline", "created_at"]

class FlashcardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Flashcard
        fields = ["id", "front", "front_image", "back", "back_image", "deck", "created_at"]
        read_only_fields = ["deck", "created_at"]

class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ["id", "name", "year", "created_at"]

class DisciplineSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source="teacher.username", read_only=True)
    decks_count = serializers.IntegerField(source="decks.count", read_only=True)
    groups_info = GroupSerializer(source="groups", many=True, read_only=True)

    class Meta:
        model = Discipline
        fields = ["id", "name", "description", "teacher", "teacher_name",
                  "groups", "groups_info", "decks_count", "created_at"]
        read_only_fields = ["teacher", "created_at"]

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ["id", "username", "email", "first_name", "last_name", "created_at"]
        read_only_fields = ["created_at"]

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ["id", "user", "role", "srs", "profile_image", "avatar_url"]

    avatar_url = serializers.SerializerMethodField()

    def get_avatar_url(self, obj):
        avatar = obj.current_avatar
        return avatar.image.url if avatar else None

    profile_image = serializers.ImageField(write_only=True, required=False)

class ReviewSerializer(serializers.Serializer):
    rating = serializers.ChoiceField(choices=["again", "hard", "good", "easy"])

class ReviewLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReviewLog
        fields = ["id", "card", "user", "algorithm", "rating", "reviewed_at", "log_data"]
        read_only_fields = fields

class TestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Test
        fields = ["id", "name", "description", "discipline", "created_at"]
        read_only_fields = ["discipline", "created_at"]