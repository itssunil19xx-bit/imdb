'''
from django.http import JsonResponse
from .models import Movie


def movie_list(request):
    movies = Movie.objects.all()
    data = {
        "movies": [
            {
                "title": movie.title,
                "description": movie.description,
                "active": movie.active
            }
            for movie in movies
        ]
    }
    return JsonResponse(data)


def movie_detail(request, pk):
    movie = Movie.objects.get(pk=pk)
    data = {
        "title": movie.title,
        "description": movie.description,
        "active": movie.active
    }
    return JsonResponse(data)
'''
