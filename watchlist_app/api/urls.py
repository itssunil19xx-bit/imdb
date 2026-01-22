from django.urls import path, include
from rest_framework.routers import DefaultRouter
from watchlist_app.api.views import (
    StreamPlatformAV,
    StreamPlatformDetailAV,
    WatchListAV,
    WatchDetailAV,
    ReviewList,
    ReviewDetail,
    ReviewCreate,
    StreamPlatformVS,
    ReviewUser,
    WatchListGV,
)
router = DefaultRouter()
router.register('stream', StreamPlatformVS, basename='streamplatform')
urlpatterns = [
    path('', include(router.urls)),
    # WatchList URLs
    path('watch/list/', WatchListAV.as_view(), name='watch-list'),
    path('watch/<int:pk>/', WatchDetailAV.as_view(), name='watch-detail'),
    path('list2/', WatchListGV.as_view(), name='watch-detail'),

    # StreamPlatform URLs
    # path('stream/', StreamPlatformAV.as_view(), name='stream-list'),
    # path('stream/<int:pk>/', StreamPlatformDetailAV.as_view(), name='stream-detail'),

    # path('review/', ReviewList.as_view(), name='review-list'),
    # path('review/<int:pk>/', ReviewDetail.as_view(), name='review-detail'),

    path('<int:pk>/review-create/',
         ReviewCreate.as_view(), name='review-create'),
    path('<int:pk>/review/', ReviewList.as_view(), name='review-list'),
    path('review/<int:pk>/', ReviewDetail.as_view(), name='review-detail'),
    path('reviews/<str:username>/', ReviewUser.as_view(),
         name='user-review-detail'),


]


# from django.urls import path
# from watchlist_app.api.views import WatchListAV, WatchDetailAV, StreamPlatformAV, StreamPlatformDetailAV

# urlpatterns = [
#     path('list/', WatchListAV.as_view(), name="movie-list"),
#     path('<int:pk>/', WatchDetailAV.as_view(), name="movie-detail"),
#     path('stream/', StreamPlatformAV.as_view(), name='stream'),
#     path('<int:pk>/', StreamPlatformDetailAV.as_view(), name='stream-list')
# ]
