from django.contrib import admin
from .models import Movie, Review, Petition, PetitionVote

class MovieAdmin(admin.ModelAdmin):
    ordering = ['name']
    search_fields = ['name']

admin.site.register(Movie, MovieAdmin)
admin.site.register(Review)


@admin.register(Petition)
class PetitionAdmin(admin.ModelAdmin):
    list_display = ('movie_title', 'created_by', 'created_at')
    search_fields = ('movie_title', 'description', 'created_by__username')


@admin.register(PetitionVote)
class PetitionVoteAdmin(admin.ModelAdmin):
    list_display = ('petition', 'voter', 'voted_at')
    search_fields = ('petition__movie_title', 'voter__username')
