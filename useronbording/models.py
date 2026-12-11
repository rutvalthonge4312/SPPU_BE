from django.conf import settings
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile"
    )
    phone_number = models.CharField(
        max_length=15,
        blank=True,
        null=True
    )
    middle_name = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )
    college_name = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Name of college / university"
    )
    role = models.CharField(
        max_length=50,
        default="user",
        blank=True,
        null=True
    )
    profile_picture = models.FileField(
        upload_to="profile_pics/",
        blank=True,
        null=True
    )
    bio = models.TextField(
        blank=True,
        null=True
    )
    is_onboarded = models.BooleanField(
        default=False,
        help_text="Indicates whether the user has completed profile setup"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"

    def __str__(self):
        return f"{self.user.username}'s Profile"


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """
    Automatically creates or saves a UserProfile whenever a User is created or updated.
    """
    if created:
        UserProfile.objects.create(user=instance)
    else:
        if hasattr(instance, "profile"):
            instance.profile.save()
