from django.db import models
from django.utils import timezone
# Create your models here.


class AdminMaster(models.Model):
    ad_id = models.AutoField(primary_key=True, unique=True)
    ad_name = models.CharField(max_length=100)
    ad_mobile = models.CharField(max_length=100)
    ad_email = models.CharField(max_length=100)
    ad_password = models.CharField(max_length=100)
    ad_role = models.CharField(max_length=100)
    ad_status = models.CharField(max_length=100, default="0")
    ad_created_by = models.CharField(max_length=100)


class Register(models.Model):
    rg_id = models.AutoField(primary_key=True, unique=True)
    rg_name = models.CharField(max_length=100)
    rg_mobile = models.CharField(max_length=100)
    rg_email = models.CharField(max_length=100)
    rg_password = models.CharField(max_length=100)
    rg_address = models.CharField(max_length=100, default="")
    rg_secret_key = models.CharField(max_length=100, default="")
    rg_status = models.CharField(max_length=100, default="0")


class PredictHistory(models.Model):
    ph_id = models.AutoField(primary_key=True)

    username = models.CharField(max_length=150, blank=True)
    bio_text = models.TextField(blank=True)

    bio_length = models.FloatField(default=0)
    has_bio = models.IntegerField(default=0)

    posts_count = models.FloatField(default=0)
    posts_per_week = models.FloatField(default=0)

    followers_count = models.FloatField(default=0)
    following_count = models.FloatField(default=0)
    followers_following_ratio = models.FloatField(default=0)

    bio_keywords_score = models.FloatField(default=0)
    account_age_days = models.FloatField(default=0)

    has_profile_picture = models.IntegerField(default=0)
    is_private = models.IntegerField(default=0)
    username_suspicious = models.IntegerField(default=0)

    prediction = models.CharField(max_length=20, default="")
    fake_confidence = models.FloatField(default=0)
    real_confidence = models.FloatField(default=0)

    reason_text = models.TextField(blank=True, null=True)

    ph_created_by = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(default=timezone.now)