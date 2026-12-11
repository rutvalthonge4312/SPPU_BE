from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from useronbording.models import UserProfile

User = get_user_model()


class UserOnboardingAPITestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_user_signup_and_auto_profile_creation(self):
        payload = {
            "username": "student1",
            "email": "student1@example.com",
            "first_name": "Ajay",
            "last_name": "Patil",
            "middle_name": "Suresh",
            "password": "Password123!",
            "re_password": "Password123!",
            "phone_number": "9998887776",
            "college_name": "DY Patil College of Engineering",
        }
        response = self.client.post("/api/user/signup/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username="student1").exists())

        user = User.objects.get(username="student1")
        self.assertTrue(hasattr(user, "profile"))
        self.assertEqual(user.profile.phone_number, "9998887776")
        self.assertEqual(user.profile.middle_name, "Suresh")
        self.assertEqual(user.profile.college_name, "DY Patil College of Engineering")

    def test_user_login_and_onboarding(self):
        user = User.objects.create_user(
            username="student2",
            email="student2@example.com",
            password="Password123!",
        )
        login_res = self.client.post(
            "/api/user/login/",
            {"username": "student2", "password": "Password123!"},
            format="json",
        )
        self.assertEqual(login_res.status_code, status.HTTP_200_OK)

        # Onboard user
        self.client.force_authenticate(user=user)
        onboard_payload = {
            "phone_number": "9123456789",
            "college_name": "MIT College of Engineering",
            "bio": "Engineering student",
        }
        onboard_res = self.client.post("/api/user/onboarding/", onboard_payload, format="json")
        self.assertEqual(onboard_res.status_code, status.HTTP_200_OK)
        self.assertTrue(onboard_res.data["profile"]["is_onboarded"])
        self.assertEqual(onboard_res.data["profile"]["college_name"], "MIT College of Engineering")

        # GET profile
        profile_res = self.client.get("/api/user/profile/")
        self.assertEqual(profile_res.status_code, status.HTTP_200_OK)
        self.assertEqual(profile_res.data["phone_number"], "9123456789")
