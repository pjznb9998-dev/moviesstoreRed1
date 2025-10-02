from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.http import HttpResponseRedirect
from django.urls import reverse, reverse_lazy
from django.views.generic import ListView, CreateView, DetailView

from .models import Movie, Review, Petition, PetitionVote
from .forms import PetitionForm


# ------------------------
# Existing movie views
# ------------------------
def index(request):
    search_term = request.GET.get('search')
    if search_term:
        movies = Movie.objects.filter(name__icontains=search_term)
    else:
        movies = Movie.objects.all()

    template_data = {
        'title': 'Movies',
        'movies': movies,
    }
    return render(request, 'movies/index.html', {'template_data': template_data})


def show(request, id):
    movie = Movie.objects.get(id=id)
    reviews = Review.objects.filter(movie=movie)

    template_data = {
        'title': movie.name,
        'movie': movie,
        'reviews': reviews,
    }
    return render(request, 'movies/show.html', {'template_data': template_data})


@login_required
def create_review(request, id):
    if request.method == 'POST' and request.POST.get('comment', '') != '':
        movie = Movie.objects.get(id=id)
        review = Review(
            comment=request.POST['comment'],
            movie=movie,
            user=request.user
        )
        review.save()
        return redirect('movies:show', id=id)
    else:
        return redirect('movies:show', id=id)


@login_required
def edit_review(request, id, review_id):
    review = get_object_or_404(Review, id=review_id)
    if request.user != review.user:
        return redirect('movies:show', id=id)

    if request.method == 'GET':
        template_data = {
            'title': 'Edit Review',
            'review': review,
        }
        return render(request, 'movies/edit_review.html', {'template_data': template_data})
    elif request.method == 'POST' and request.POST.get('comment', '') != '':
        review.comment = request.POST['comment']
        review.save()
        return redirect('movies:show', id=id)
    else:
        return redirect('movies:show', id=id)


@login_required
def delete_review(request, id, review_id):
    review = get_object_or_404(Review, id=review_id, user=request.user)
    review.delete()
    return redirect('movies:show', id=id)


# ------------------------
# Petitions feature
# ------------------------
class PetitionListView(ListView):
    model = Petition
    template_name = 'movies/petitions_list.html'
    context_object_name = 'petitions'

    def get_queryset(self):
        return Petition.objects.annotate(yes_count=Count('votes')).select_related('created_by')


class PetitionCreateView(LoginRequiredMixin, CreateView):
    model = Petition
    form_class = PetitionForm
    template_name = 'movies/petitions_form.html'
    success_url = reverse_lazy('movies:petition_list')

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        messages.success(self.request, 'Petition created!')
        return super().form_valid(form)


class PetitionDetailView(DetailView):
    model = Petition
    template_name = 'movies/petitions_detail.html'
    context_object_name = 'petition'

    def get_queryset(self):
        return Petition.objects.annotate(yes_count=Count('votes')).select_related('created_by')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        u = self.request.user
        ctx['already_voted'] = u.is_authenticated and PetitionVote.objects.filter(
            petition=self.object, voter=u
        ).exists()
        return ctx


@login_required
def petition_vote_yes(request, pk):
    petition = get_object_or_404(Petition, pk=pk)
    _, created = PetitionVote.objects.get_or_create(petition=petition, voter=request.user)
    if created:
        messages.success(request, 'Your “Yes” vote has been recorded.')
    else:
        messages.info(request, 'You already voted “Yes” on this petition.')
    return HttpResponseRedirect(reverse('movies:petition_detail', args=[petition.pk]))
