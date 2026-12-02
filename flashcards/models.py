import json
import random
from enum import Enum

from django.contrib.auth.models import User
from django.db import models, transaction
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from fsrs import Card as FSRSCard, Rating
from sm_2 import Card as SM2Card


# Create your models here.
class Profile(models.Model):
    class Role(models.IntegerChoices):
        undefined = 0
        teacher = 1
        student = 2

    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    current_avatar = models.ForeignKey(
        "ProfileAvatar",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )
    role = models.IntegerField(choices=Role, default=Role.undefined)

    totp_key = models.TextField(null=True, blank=True, editable=False)

    def set_avatar(self, image):
        with transaction.atomic():
            avatar = self.avatars.create(image=image)
            self.current_avatar = avatar
            self.save(update_fields=["current_avatar"])
        return avatar

    class UseSRS(models.IntegerChoices):
        sm2 = 1
        fsrs = 2

    srs = models.IntegerField(choices=UseSRS, null=True, blank=True)

    def __str__(self):
        return f'{self.user} ({self.get_role_display()})'


class ProfileAvatar(models.Model):
    profile = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        related_name="avatars",
    )
    image = models.ImageField(upload_to="avatars/")
    uploaded_at = models.DateTimeField(auto_now_add=True)

@receiver(post_save, sender=User)
def on_user_create(sender, instance, created, *args, **kwargs):
    if created:
        Profile.objects.create(user=instance,
                               role=Profile.Role.undefined,
                               srs=random.choice(list(Profile.UseSRS)))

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
    front_image = models.ImageField(upload_to='flashcards/', null=True, blank=True)
    back = models.CharField(max_length=100)
    back_image = models.ImageField(upload_to='flashcards/', null=True, blank=True)
    
    card_data_fsrs = models.JSONField(default=dict)
    card_data_sm2 = models.JSONField(default=dict)

    deck = models.ForeignKey('Deck', on_delete=models.CASCADE, related_name='flashcards')
    created_at = models.DateTimeField(default=timezone.now)

    def get_fsrs_card(self):
        if self.card_data_fsrs:
            return FSRSCard.from_json(json.dumps(self.card_data_fsrs))
        return FSRSCard()

    def set_fsrs_card(self, card):
        self.card_data_fsrs = json.loads(card.to_json())
    def __str__(self):
        return f'{self.front} {self.back}'

    def get_sm2_card(self):
        if self.card_data_sm2:
            return SM2Card.from_dict(self.card_data_sm2)
        return SM2Card(card_id=self.pk)

    def set_sm2_card(self, card):
        self.card_data_sm2 = card.to_dict()

class ReviewLog(models.Model):
    card = models.ForeignKey(Flashcard, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    algorithm = models.IntegerField(choices=Profile.UseSRS)
    rating = models.SmallIntegerField(choices=[(r.value, r.name) for r in Rating])
    reviewed_at = models.DateTimeField(default=timezone.now)
    log_data = models.JSONField(default=dict)

    def __str__(self):
        return f'{self.user} ({self.algorithm})'

class Deck(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()

    discipline = models.ForeignKey('Discipline', on_delete=models.CASCADE, related_name='decks')
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'{self.title}'

class Test(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    discipline = models.ForeignKey('Discipline', on_delete=models.CASCADE, related_name='tests')
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'{self.name}'

class Question(models.Model):
    text = models.TextField()
    test = models.ForeignKey('Test', on_delete=models.CASCADE, related_name='questions')
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'{self.text}'

class Answer(models.Model):
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, related_name="answers"
    )
    text = models.TextField()
    is_correct = models.BooleanField(default=False)


class TestAttempt(models.Model):
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name="attempts")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    correct_count = models.PositiveIntegerField()
    question_count = models.PositiveIntegerField()
    passed = models.BooleanField(null=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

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
