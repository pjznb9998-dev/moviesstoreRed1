from django.urls import path
from . import views

app_name = 'movies'

urlpatterns = [
    # movie routes
    path('', views.index, name='index'),
    path('<int:id>/', views.show, name='show'),
    path('<int:id>/review/create/', views.create_review, name='create_review'),
    path('<int:id>/review/<int:review_id>/edit/', views.edit_review, name='edit_review'),
    path('<int:id>/review/<int:review_id>/delete/', views.delete_review, name='delete_review'),

    # petition routes
# petitions
    path('petitions/new/', views.PetitionCreateView.as_view(), name='petition_create'),
    path('petitions/<int:pk>/vote/', views.petition_vote_yes, name='petition_vote'),
    path('petitions/<int:pk>/', views.PetitionDetailView.as_view(), name='petition_detail'),
    path('petitions/', views.PetitionListView.as_view(), name='petition_list'),

]
