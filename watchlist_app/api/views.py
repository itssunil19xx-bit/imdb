from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from rest_framework import status
from rest_framework import generics, mixins
from rest_framework import viewsets
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAdminUser, IsAuthenticated, IsAuthenticatedOrReadOnly
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters

# from rest_framework.permissions import IsAuthenticated
# from rest_framework.authentication import BasicAuthentication
from django.shortcuts import get_object_or_404


from watchlist_app.models import WatchList, StreamPlatform, Review
from watchlist_app.api.serializers import WatchListSerializers, StreamPlatformSerializers, ReviewSerializers
from watchlist_app.api.permissions import IsAdminOrReadOnly, ReviewUserOrReadOnly
from watchlist_app.api.pagination import WatchListPagination, WatchListLOPagination, WatchListCPagination

# using modelviewset


class StreamPlatformVS(viewsets.ModelViewSet):
    queryset = StreamPlatform.objects.all()
    serializer_class = StreamPlatformSerializers
    permission_classes = [IsAdminOrReadOnly]


# using only generic / concrete view class


class ReviewCreate(generics.CreateAPIView):
    serializer_class = ReviewSerializers
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Review.objects.all()

    def perform_create(self, serializer):
        pk = self.kwargs['pk']
        movie = WatchList.objects.get(pk=pk)
        review_user = self.request.user
        review_queryset = Review.objects.filter(
            watchlist=movie, review_user=review_user)
        if review_queryset.exists():
            raise ValidationError('yov have already reviewed this movie')

        if movie.number_rating == 0:
            movie.avg_rating = serializer.validated_data['rating']
        else:
            movie.avg_rating = ((
                movie.avg_rating + serializer.validated_data['rating'])/2)

        movie.number_rating = movie.number_rating + 1
        movie.save()

        serializer.save(watchlist=movie, review_user=review_user)


class ReviewUser(generics.ListAPIView):
    serializer_class = ReviewSerializers
    # permission_classes = [IsAuthenticated]

    def get_queryset(self):
        username = self.kwargs['username']
        return Review.objects.filter(review_user__username=username)


class ReviewList(generics.ListAPIView):
    serializer_class = ReviewSerializers
    # permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['review_user__username', 'active']

    def get_queryset(self):
        pk = self.kwargs['pk']
        return Review.objects.filter(watchlist__id=pk).select_related('review_user', 'watchlist')


class ReviewDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Review.objects.all()
    serializer_class = ReviewSerializers
    permission_classes = [ReviewUserOrReadOnly]


class StreamPlatformAV(APIView):
    permission_classes = [IsAdminOrReadOnly]

    def get(self, request):
        platforms = StreamPlatform.objects.all()
        serializer = StreamPlatformSerializers(platforms, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = StreamPlatformSerializers(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class StreamPlatformDetailAV(APIView):
    permission_classes = [IsAdminOrReadOnly]

    def get(self, request, pk):
        platform = StreamPlatform.objects.filter(pk=pk).first()
        if platform is None:
            return Response({'error': 'platform not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = StreamPlatformSerializers(platform)
        return Response(serializer.data)

    def put(self, request, pk):
        platform = StreamPlatform.objects.filter(pk=pk).first()
        if platform is None:
            return Response({'error': 'platform not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = StreamPlatformSerializers(platform, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        platform = StreamPlatform.objects.filter(pk=pk).first()
        if platform is None:
            return Response({'error': 'platform not found'}, status=status.HTTP_404_NOT_FOUND)

        platform.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class WatchListGV(generics.ListAPIView):
    permission_classes = [IsAdminOrReadOnly]
    pagination_class = WatchListCPagination
    queryset = WatchList.objects.all()
    serializer_class = WatchListSerializers
    filter_backends = [filters.SearchFilter]
    search_fields = ['title', 'platform__name']


class WatchListAV(APIView):
    permission_classes = [IsAdminOrReadOnly]

    def get(self, request):
        movies = WatchList.objects.all()
        serializer = WatchListSerializers(movies, many=True)
        return Response(serializer.data)

    def post(self, request):
        # Decide if this is a list or just one obj
        is_bulk = isinstance(request.data, list)

        serializer = WatchListSerializers(data=request.data, many=is_bulk)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # def post(self, request):
    #     serializer = WatchListSerializers(data=request.data)
    #     if serializer.is_valid():
    #         serializer.save()
    #         return Response(serializer.data, status=status.HTTP_201_CREATED)
    #     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class WatchDetailAV(APIView):
    permission_classes = [IsAdminOrReadOnly]

    def get_object(self, pk):
        return WatchList.objects.filter(pk=pk).first()

    def get(self, request, pk):
        movie = self.get_object(pk)
        if movie is None:
            return Response({'error': 'Movie not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = WatchListSerializers(movie)
        return Response(serializer.data)

    def put(self, request, pk):
        movie = self.get_object(pk)
        if movie is None:
            return Response({'error': 'Movie not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = WatchListSerializers(movie, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        movie = self.get_object(pk)
        if movie is None:
            return Response({'error': 'Movie not found'}, status=status.HTTP_404_NOT_FOUND)

        movie.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework import status
# from watchlist_app.models import WatchList, StreamPlatform
# from watchlist_app.api.serializers import WatchListSerializers, StreamPlatformSerializers


# # using viewset
# class StreamPlatformVS(viewsets.ViewSet):
#     queryset = StreamPlatform.objects.all()
#     serializer_class = StreamPlatformSerializers

#     def get_object(self, pk):
#         return get_object_or_404(self.queryset, pk=pk)

#     def list(self, request):
#         WatchList = self.serializer_class(self.queryset, many=True)
#         return Response(WatchList.data)

#     def retrieve(self, request, pk=None):
#         instance = self.get_object(pk)
#         WatchList = self.serializer_class(instance)
#         return Response(WatchList.data)

#     def create(self, request):
#         serializer = self.serializer_class(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#     def update(self, request, pk):
#         instance = self.get_object(pk)
#         serializer = StreamPlatformSerializers(
#             instance=instance, data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# using mixins and genericAPIView together
# class ReviewDetail(mixins.RetrieveModelMixin, generics.GenericAPIView):
#     queryset = Review.objects.all()
#     serializer_class = ReviewSerializers

#     def get(self, request, *args, **kwargs):
#         return self.retrieve(request, *args, **kwargs)


# class ReviewList(mixins.ListModelMixin, mixins.CreateModelMixin, mixins.DestroyModelMixin, generics.GenericAPIView):
#     queryset = Review.objects.all()
#     serializer_class = ReviewSerializers

#     def get(self, request, *args, **kwargs):
#         return self.list(request, *args, **kwargs)

#     def post(self, request, *args, **kwargs):
#         return self.create(request, *args, **kwargs)

#     def delete(self, request, *args, **kwargs,):
#         return self.destroy(request, *args, **kwargs)


# class StreamPlatformAV(APIView):
#     def get(self, request):
#         platforms = StreamPlatform.objects.all()
#         serializer = StreamPlatformSerializers(platforms, many=True)
#         return Response(serializer.data)

#     def post(self, request):
#         serializer = StreamPlatformSerializers(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         else:
#             return Response(serializer.errors)


# class StreamPlatformDetailAV(APIView):
#     def get(self, request, pk):
#         platform = StreamPlatform.objects.get(pk=pk)
#         if platform is None:
#             return Response({'error': 'platform not found'}, status=status.HTTP_404_NOT_FOUND)
#         else:
#             serializer = StreamPlatformSerializers(platform)
#             return Response(serializer.data)

#     def put(self, request, pk):
#         platform = StreamPlatform.objects.get(pk=pk)
#         if platform is None:
#             return Response({}'error': 'platform not found'}, status = status.HTTP_404_NOT_FOUND)
#             serializer = StreamPlatformSerializers(
#               platform, data = request.data)
#             if serializer.is_valid():
#                serializer.save()
#                return Response(serializer.data)
#             else:
#                return Response(serializer.errors, status=status.HTTP_404_NOT_FOUND)

# class WatchListAV(APIView):

#     def get(self, request):
#                movies = WatchList.objects.all()
#                serializer = WatchListSerializers(movies, many=True)
#                return Response(serializer.data)

#     def post(self, request):
#                 serializer = WatchListSerializers(data=request.data)
#                 if serializer.is_valid():
#                  serializer.save()
#                 return Response(serializer.data, status=status.HTTP_201_CREATED)
#                 return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# class WatchDetailAV(APIView):

#     def get_object(self, pk):
#                 try:
#                        return WatchList.objects.get(pk=pk)
#                        except WatchList.DoesNotExist:
#                         return None

#                def get(self, request, pk):
#                 movie= self.get_object(pk)
#                if movie is None:
#                return Response({'error': 'Movie not found'}, status=status.HTTP_404_NOT_FOUND)
#                 serializer= WatchListSerializers(movie)
#                return Response(serializer.data)

#                def put(self, request, pk):
#                 movie= self.get_object(pk)
#                if movie is None:
#                return Response({'error': 'Movie not found'}, status=status.HTTP_404_NOT_FOUND)
#                 serializer= WatchListSerializers(movie, data=request.data)
#                if serializer.is_valid():
#                serializer.save()
#                return Response(serializer.data)
#                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#                def delete(self, request, pk):
#                 movie= self.get_object(pk)
#                if movie is None:
#                return Response({'error': 'Movie not found'}, status=status.HTTP_404_NOT_FOUND)
#                movie.delete()
#                return Response(status=status.HTTP_204_NO_CONTENT)


#                # Function based views
#                 # @api_view(['GET', 'POST'])
#                # def movie_list(request):
#                         #   if request.method == 'GET':
#                         #     serializer = MovieSerializers(movies, many=True)
#                         #     return Response(serializer.data)

#                         # if request.method == 'POST':
#                         #   serializer = MovieSerializers(data=request.data)
#                         #  if serializer.is_valid():
#                         #     serializer.save()
#                         #    return Response(serializer.data)
#                         # else:
#                         #   return Response(serializer.errors)


#                         # @api_view(['PUT', 'GET', 'DELETE'])
#                         # def movie_detail(request, pk):
#                         #   if request.method == 'GET':
#                         #      try:
#                         #         movie = Movie.objects.get(pk=pk)
#                         #    except Movie.DoesNotExist:
#                         #       return Response({'error': 'movie not found'}, status=status.HTTP_404_NOT_FOUND)
#                         #      serializer = MovieSerializers(movie)
#                         #     return Response(serializer.data)

#                         # if request.method == 'PUT':
#                         #   movie = Movie.objects.get(pk=pk)
#                         #  serializer = MovieSerializers(movie, data=request.data)
#                         # if serializer.is_valid():
#                         #    serializer.save()
#                         #   return Response(serializer.data)
#                         # else:
#                         #    return Response(serializer.errors)

#                         # if request.method == 'DELETE':
#                         #   movie = Movie.objects.get(pk=pk)
#                         #  movie.delete()
#                         # return Response(status=status.HTTP_204_NO_CONTENT)
