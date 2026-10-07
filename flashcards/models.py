import json
from enum import Enum

from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from fsrs import Card


# Create your models here.
class Profile(models.Model):
    class Role(models.IntegerChoices):
        undefined = 0
        teacher = 1
        student = 2

    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    role = models.IntegerField(choices=Role, default=Role.undefined)

    def __str__(self):
        return f'{self.user} ({self.get_role_display()})'


@receiver(post_save, sender=User)
def on_user_create(sender, instance, created, *args, **kwargs):
    if created:
        Profile.objects.create(user=instance, role=Profile.Role.undefined)

class CardState(Enum):
    NEW = 0
    LEARNING = 1
    REVIEW = 2
    RELEARNING = 3

    @classmethod
    def choices(cls):
        print(tuple((i.name, i.value) for i in cls))
        return tuple((i.name, i.value) for i in cls)


class Flashcard(models.Model):
    front = models.CharField(max_length=100)
    back = models.CharField(max_length=100)

    card_data_fsrs = models.JSONField(default=dict)

    deck = models.ForeignKey('Deck', on_delete=models.CASCADE, related_name='flashcards')
    created_at = models.DateTimeField(default=timezone.now)

    def get_fsrs_card(self):
        if self.card_data:
            return Card.from_json(json.dumps(self.card_data_fsrs))
        return Card()

    def set_fsrs_card(self, card):
        self.card_data_fsrs = json.loads(card.to_json())
    def __str__(self):
        return f'{self.front} {self.back}'

class SuperMemoParameters(models.Model):
    card = models.ForeignKey('Flashcard', on_delete=models.CASCADE, related_name='parameters_sm')

    n = models.SmallIntegerField(default=0)
    ef = models.FloatField(default=2.5)
    interval = models.SmallIntegerField(default=0)
    due = models.DateTimeField(default=timezone.now)

class FSRSParameters(models.Model):
    card = models.ForeignKey('Flashcard', on_delete=models.CASCADE, related_name='parameters_fsrs')

    stability = models.FloatField(default=None)
    difficulty = models.FloatField(default=None)
    state = models.IntegerField(default=CardState.NEW, choices=CardState.choices())
    step = models.IntegerField(default=0)
    due = models.DateTimeField(default=timezone.now)
    last_review = models.DateTimeField(default=None)


class Deck(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()

    discipline = models.ForeignKey('Discipline', on_delete=models.CASCADE, related_name='decks')
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'{self.title}'

class Group(models.Model):
    name = models.CharField(max_length=100)
    year = models.SmallIntegerField()
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'{self.name}'

    class Meta:
        verbose_name = 'Student Group'

class Discipline(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, default='')
    groups = models.ManyToManyField(Group, related_name='disciplines', blank=True)
    teacher = models.ForeignKey(User, on_delete=models.DO_NOTHING)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'{self.name}'