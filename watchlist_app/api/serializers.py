from rest_framework import serializers
from watchlist_app.models import WatchList, StreamPlatform, Review


# class ReviewSerializers(serializers.ModelSerializer):

#     review_user = serializers.StringRelatedField(read_only=True)

#     class Meta:
#         model = Review
#         # fields = "__all__"
#         exclude = ['watchlist',]
class ReviewSerializers(serializers.ModelSerializer):
    review_user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Review
        exclude = ['watchlist']
        read_only_fields = ['review_user']


class WatchListSerializers(serializers.ModelSerializer):
    # len_name = serializers.SerializerMethodField()
    # reviews = ReviewSerializers(many=True, read_only=True)
    platform = serializers.CharField(source='platform.name', read_only=True)

    class Meta:
        model = WatchList
        fields = "__all__"


class StreamPlatformSerializers(serializers.ModelSerializer):
    watchlist = WatchListSerializers(
        many=True, read_only=True)  # nested serializer

    class Meta:
        model = StreamPlatform
        fields = '__all__'

    # def get_len_name(self, object):
    #     return len(object.name)
    #     l
    # # GLOBAL VALIDATION

    # def validate(self, data):
    #     if data['name'] == data['description']:

    #         raise serializers.ValidationError(
    #             {"non_field_error": "name and description should not match"}
    #         )
    #     return data

    # # FIELD-LEVEL VALIDATION
    # def validate_name(self, value):
    #     if len(value) < 3:

    #         raise serializers.ValidationError("movie name is too short")
    #     return value


# class MovieSerializers(serializers.Serializer):
#     id = serializers.IntegerField(read_only=True)
#     name = serializers.CharField()
#     description = serializers.CharField()
#     active = serializers.BooleanField()

#     def create(self, validated_data):
#         return Movie.objects.create(**validated_data)

#     def update(self, instance, validated_data):
#         instance.name = validated_data.get('name', instance.name)
#         instance.description = validated_data.get(
#             'description', instance.description)
#         instance.active = validated_data.get('active', instance.active)
#         instance.save()
#         return instance

#     # GLOBAL VALIDATION
#     def validate(self, data):
#         if data['name'] == data['description']:
#             # Use RAISE (not return)
#             raise serializers.ValidationError(
#                 {"non_field_error": "name and description should not match"}
#             )
#         return data

#     # FIELD-LEVEL VALIDATION
#     def validate_name(self, value):
#         if len(value) < 3:
#             # Use RAISE (not return)
#             raise serializers.ValidationError("movie name is too short")
#         return value
