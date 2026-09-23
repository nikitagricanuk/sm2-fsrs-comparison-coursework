from django.contrib import admin

from flashcards.models import User, Discipline, Profile, Group


# Register your models here.
@admin.register(Discipline)
class DisciplineAdmin(admin.ModelAdmin):
    pass

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    pass

@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    pass