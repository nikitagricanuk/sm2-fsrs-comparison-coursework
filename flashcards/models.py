from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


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


class Flashcard(models.Model):
    front = models.CharField(max_length=100)
    back = models.CharField(max_length=100)

    deck = models.ManyToManyField('Deck', related_name='flashcards')

    def __str__(self):
        return f'{self.front} {self.back}'


class Deck(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()

    def __str__(self):
        return f'{self.title}'

class Group(models.Model):
    name = models.CharField(max_length=100)
    year = models.SmallIntegerField()
    def __str__(self):
        return f'{self.title}'

    class Meta:
        verbose_name = 'Student Group'

class Discipline(models.Model):
    name = models.CharField(max_length=100)
    group = models.ForeignKey(Group, on_delete=models.DO_NOTHING)
    teacher = models.ForeignKey(User, on_delete=models.DO_NOTHING)
    def __str__(self):
        return f'{self.title}'