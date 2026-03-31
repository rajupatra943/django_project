from django.db import models
from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType

class SiteSettings(models.Model):
    site_name = models.CharField(max_length=100, default='Patra Connect')
    site_logo = models.ImageField(upload_to='site/', blank=True, null=True)
    registrations_enabled = models.BooleanField(default=True)
    chat_rules = models.TextField(blank=True, default='1. Be respectful\n2. No spam\n3. No harassment')
    max_upload_size_mb = models.IntegerField(default=10)
    ai_moderation_enabled = models.BooleanField(default=True)
    maintenance_mode = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "Site Settings"

    def __str__(self):
        return self.site_name

    def save(self, *args, **kwargs):
        if not self.pk and SiteSettings.objects.exists():
            return # Only one instance allowed
        return super().save(*args, **kwargs)

class Report(models.Model):
    REPORT_STATUS = (
        ('pending', 'Pending'),
        ('reviewed', 'Reviewed'),
        ('action_taken', 'Action Taken'),
        ('dismissed', 'Dismissed'),
    )
    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='reports_filed')
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=REPORT_STATUS, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Report by {self.reporter} on {self.content_type}"

class AdminNotification(models.Model):
    NOTIFICATION_TYPES = (
        ('registration', 'New User Registration'),
        ('report', 'New Content Report'),
        ('suspicious', 'Suspicious Activity'),
        ('system', 'System Alert'),
    )
    type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES)
    message = models.TextField()
    link = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.get_type_display()}: {self.message[:30]}"

class ModerationLog(models.Model):
    admin = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=100) # e.g., "Banned User", "Deleted Message"
    target_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='moderation_actions')
    details = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.admin} - {self.action} - {self.timestamp}"
