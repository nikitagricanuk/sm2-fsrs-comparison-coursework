from django.db import transaction
from rest_framework import serializers

from flashcards.models import Answer, Deck, Group, Discipline, Flashcard, Profile, Question, ReviewLog, Test


class DeckSerializer(serializers.ModelSerializer):
    discipline_name = serializers.CharField(source="discipline.name", read_only=True)

    class Meta:
        model = Deck
        fields = ["id", "title", "description", "discipline", "discipline_name", "created_at"]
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
    groups_info =  GroupSerializer(source="groups", many=True, read_only=True)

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

class TestQuestionSerializer(serializers.ModelSerializer):
    question_text = serializers.CharField(source="text")
    options = serializers.ListField(child=serializers.DictField(), allow_empty=False)
    class Meta:
        model = Question
        fields = ["id", "test", "question_text", "options"]
        read_only_fields = ["test"]

    def to_representation(self, question):
        return {
            "id": question.pk,
            "test": question.test_id,
            "question_text": question.text,
            "options": [
                {"id": answer.pk, "label": answer.text, "is_correct": answer.is_correct}
                for answer in question.answers.order_by("pk")
            ],
        }

    @transaction.atomic
    def create(self, validated_data):
        options = validated_data.pop("options")
        question = super().create(validated_data)
        self.save_options(question, options)
        return question

    @transaction.atomic
    def update(self, instance, validated_data):
        options = validated_data.pop("options", None)
        question = super().update(instance, validated_data)
        if options is not None:
            self.save_options(question, options)
        return question

    def save_options(self, question, options):
        answers = question.answers
        kept_ids = []

        for option in options:
            fields = {"text": option["label"], "is_correct": option["is_correct"]}
            option_id = option.get("id")

            if option_id is None:
                option_id = answers.create(**fields).pk
            else:
                answers.filter(pk=option_id).exclude(**fields).update(**fields)

            kept_ids.append(option_id)

        answers.exclude(pk__in=kept_ids).delete() # delete any answers that were not included in the new options list, aka leftover answers