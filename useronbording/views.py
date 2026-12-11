from django.contrib.auth import authenticate, login, logout
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import UserProfile
from .serializers import (
    UserOnboardingSerializer,
    UserProfileSerializer,
    UserRegistrationSerializer,
)


@api_view(["POST"])
@permission_classes([AllowAny])
def signup_view(request):
    """
    POST /api/user/signup/
    Registers a new user and creates their onboarding profile.
    """
    serializer = UserRegistrationSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        profile, _ = UserProfile.objects.get_or_create(user=user)
        return Response(
            {
                "message": "User registered successfully.",
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                },
                "profile": UserProfileSerializer(profile).data,
            },
            status=status.HTTP_201_CREATED,
        )
    return Response(
        {"message": "Registration failed", "errors": serializer.errors},
        status=status.HTTP_400_BAD_REQUEST,
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    """
    POST /api/user/login/
    Logs in an existing user with username/email and password.
    """
    username = request.data.get("username") or request.data.get("email")
    password = request.data.get("password")

    if not username or not password:
        return Response(
            {"message": "Please provide both username/email and password."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    user = authenticate(request, username=username, password=password)
    if user is None:
        return Response(
            {"message": "Invalid username or password."},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    login(request, user)
    profile, _ = UserProfile.objects.get_or_create(user=user)

    return Response(
        {
            "message": "Login successful.",
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "first_name": user.first_name,
                "last_name": user.last_name,
            },
            "profile": UserProfileSerializer(profile).data,
        },
        status=status.HTTP_200_OK,
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """
    POST /api/user/logout/
    Logs out the authenticated user.
    """
    logout(request)
    return Response({"message": "Logout successful."}, status=status.HTTP_200_OK)


@api_view(["GET", "PUT", "PATCH"])
@permission_classes([IsAuthenticated])
def user_profile_view(request):
    """
    GET: Get current logged-in user profile.
    PUT/PATCH: Update profile details.
    """
    profile, _ = UserProfile.objects.get_or_create(user=request.user)

    if request.method == "GET":
        serializer = UserProfileSerializer(profile)
        return Response(serializer.data, status=status.HTTP_200_OK)

    serializer = UserProfileSerializer(
        profile,
        data=request.data,
        partial=(request.method == "PATCH"),
    )
    if serializer.is_valid():
        updated_profile = serializer.save()
        return Response(
            UserProfileSerializer(updated_profile).data,
            status=status.HTTP_200_OK,
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def onboarding_view(request):
    """
    POST /api/user/onboarding/
    Complete student onboarding (select branch, pattern, year of study, semester, college, PRN).
    """
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    serializer = UserOnboardingSerializer(profile, data=request.data, partial=True)
    if serializer.is_valid():
        updated_profile = serializer.save()
        return Response(
            {
                "message": "Onboarding completed successfully.",
                "profile": UserProfileSerializer(updated_profile).data,
            },
            status=status.HTTP_200_OK,
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
