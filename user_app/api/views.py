from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from rest_framework.authtoken.models import Token
from user_app.api.serializer import RegistrationSerializer
from user_app import models


@api_view(['post'])
def logout_view(request):
    if request.method == 'POST':
        request.user.auth_token.delete()
        return Response(status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    serializer = RegistrationSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    account = serializer.save()

    token, _ = Token.objects.get_or_create(user=account)

    data = {
        "response": "Registration successful",
        "username": account.username,
        "email": account.email,
        "token": token.key,
    }

    return Response(data, status=status.HTTP_201_CREATED)

# @api_view(['POST'])
# @permission_classes([AllowAny])
# def register_view(request):
#     serializer = RegistrationSerializer(data=request.data)

#     data = {}

#     if serializer.is_valid():
#         account = serializer.save()
#         data['response'] = 'Registration successful'
#         data['username'] = account.username
#         data['email'] = account.email
#     else:
#         data = serializer.errors

#         # token already created by signal
#         token = Token.objects.get(user=account).key
#         data['token'] = token

#         return Response(data)

# from rest_framework.decorators import api_view, permission_classes
# from rest_framework.permissions import AllowAny
# from rest_framework.response import Response
# from rest_framework import status
# from rest_framework.authtoken.models import Token
# from user_app.api.serializer import RegistrationSerializer


# @api_view(['POST'])
# @permission_classes([AllowAny])
# def register_view(request):
#     serializer = RegistrationSerializer(data=request.data)

#     if serializer.is_valid():
#         user = serializer.save()  # capture the user instance

#         token = Token.objects.get(user=user)  # auto-created via signal

#         return Response(
#             {
#                 'response': 'registration success',
#                 'user': serializer.data,
#                 'token': token.key
#             },
#             status=status.HTTP_201_CREATED
#         )

#     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# from rest_framework.decorators import api_view, permission_classes
# from rest_framework.permissions import AllowAny
# from rest_framework.response import Response
# from rest_framework import status
# from rest_framework.authtoken.models import Token
# from user_app.api.serializer import RegistrationSerializer


# @api_view(['POST'])
# @permission_classes([AllowAny])
# def register_view(request):
#     serializer = RegistrationSerializer(data=request.data)
#     if serializer.is_valid():
#         serializer.save()
#     token = Token.objects.get(user=user)
#     return Response({
#         'response': 'registration sucess',
#         'user': serializer.data,
#         'token': token.key
#     }, status=status.HTTP_201_CREATED)

#     # return Response(serializer.data, status=status.HTTP_201_CREATED)
#     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
