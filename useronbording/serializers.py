from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import UserProfile

User = get_user_model()


class UserProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)
    first_name = serializers.CharField(source="user.first_name", read_only=True)
    last_name = serializers.CharField(source="user.last_name", read_only=True)

    class Meta:
        model = UserProfile
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "middle_name",
            "phone_number",
            "college_name",
            "role",
            "profile_picture",
            "bio",
            "is_onboarded",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "is_onboarded", "created_at", "updated_at"]


class UserOnboardingSerializer(serializers.ModelSerializer):
    """
    Serializer used specifically to submit or update user profile onboarding details.
    """
    first_name = serializers.CharField(required=False, write_only=True)
    last_name = serializers.CharField(required=False, write_only=True)

    class Meta:
        model = UserProfile
        fields = [
            "first_name",
            "last_name",
            "middle_name",
            "phone_number",
            "college_name",
            "role",
            "bio",
        ]

    def update(self, instance, validated_data):
        first_name = validated_data.pop("first_name", None)
        last_name = validated_data.pop("last_name", None)

        if first_name is not None or last_name is not None:
            user = instance.user
            if first_name is not None:
                user.first_name = first_name
            if last_name is not None:
                user.last_name = last_name
            user.save()

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.is_onboarded = True
        instance.save()
        return instance


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    re_password = serializers.CharField(write_only=True, required=False)
    middle_name = serializers.CharField(required=False, allow_blank=True)
    phone_number = serializers.CharField(required=False, allow_blank=True)
    college_name = serializers.CharField(required=False, allow_blank=True)
    role = serializers.CharField(required=False, default="user")

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "first_name",
            "last_name",
            "middle_name",
            "password",
            "re_password",
            "phone_number",
            "college_name",
            "role",
        ]
        extra_kwargs = {
            "username": {"required": False},
            "email": {"required": True},
        }

    def validate(self, attrs):
        re_password = attrs.get("re_password")
        if re_password and attrs.get("password") != re_password:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop("re_password", None)
        middle_name = validated_data.pop("middle_name", None)
        phone_number = validated_data.pop("phone_number", None)
        college_name = validated_data.pop("college_name", None)
        role = validated_data.pop("role", "user")

        email = validated_data.get("email")
        username = validated_data.get("username") or email

        user = User.objects.create_user(
            username=username,
            email=email,
            password=validated_data.get("password"),
            first_name=validated_data.get("first_name", ""),
            last_name=validated_data.get("last_name", ""),
        )

        # Profile is created via post_save signal; update additional profile fields
        profile, _ = UserProfile.objects.get_or_create(user=user)
        if middle_name:
            profile.middle_name = middle_name
        if phone_number:
            profile.phone_number = phone_number
        if college_name:
            profile.college_name = college_name
        if role:
            profile.role = role
        profile.save()

        return user
