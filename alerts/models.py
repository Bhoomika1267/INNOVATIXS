from django.db import models
from django.contrib.auth.models import User

# ----------------------------
# 🌪️ ALERT MODEL
# ----------------------------
class Alert(models.Model):
    LEVEL_CHOICES = [
        ('info', 'Info'),
        ('warn', 'Warning'),
        ('crit', 'Critical'),
    ]

    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    level = models.CharField(max_length=10, choices=LEVEL_CHOICES, default='info')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')

    # address: make optional with safe default so DB migrations won't prompt
    address = models.CharField(max_length=255, blank=True, default='', help_text="Optional human-readable address")

    # safe defaults + allow NULL so migrations won't prompt
    lat = models.FloatField(default=0.0, null=True, blank=True, help_text="Latitude (decimal degrees)")
    lon = models.FloatField(default=0.0, null=True, blank=True, help_text="Longitude (decimal degrees)")

    source = models.CharField(max_length=100, default='manual', blank=True)
    credibility_score = models.FloatField(default=0.5)
    radius = models.PositiveIntegerField(default=0, help_text="Radius in meters (optional)")

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Alert'
        verbose_name_plural = 'Alerts'

    def __str__(self):
        return f"[{self.level.upper()}] {self.title}"


# ----------------------------
# 🧍 CITIZEN REPORT MODEL
# ----------------------------
class CitizenReport(models.Model):
    name = models.CharField(max_length=100, blank=True, null=True)
    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        default='',
        help_text="Optional phone number of reporter"
    )
    message = models.TextField(blank=True, null=True)
    lat = models.FloatField(default=0.0, null=True, blank=True)
    lon = models.FloatField(default=0.0, null=True, blank=True)
    credibility_score = models.FloatField(default=0.5)
    verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Citizen Report'
        verbose_name_plural = 'Citizen Reports'

    def __str__(self):
        short = (self.message[:50] + '...') if self.message and len(self.message) > 50 else (self.message or "No message")
        return f"{(self.name or 'anon')} — {short}"


# ----------------------------
# 🏥 RESOURCE MODEL
# ----------------------------
class Resource(models.Model):
    RESOURCE_TYPES = [
        ('fire', 'Fire Department'),
        ('medical', 'Medical'),
        ('rescue', 'Rescue Team'),
        ('supply', 'Supply Depot'),
        ('shelter', 'Relief Shelter'),
    ]

    name = models.CharField(max_length=150)
    type = models.CharField(max_length=50, choices=RESOURCE_TYPES)
    contact = models.CharField(max_length=50, blank=True, default='')
    lat = models.FloatField(default=0.0, null=True, blank=True)
    lon = models.FloatField(default=0.0, null=True, blank=True)
    available = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Resource'
        verbose_name_plural = 'Resources'

    def __str__(self):
        return f"{self.name} ({self.get_type_display()})"


# ----------------------------
# 🚑 VOLUNTEER MODEL
# ----------------------------
class Volunteer(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20, blank=True, null=True, default='')
    location = models.CharField(max_length=200, blank=True)
    skills = models.TextField(blank=True, help_text="Comma separated list of skills")
    available = models.BooleanField(default=True)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['user__username']
        verbose_name = 'Volunteer'
        verbose_name_plural = 'Volunteers'

    def __str__(self):
        return getattr(self.user, 'username', str(self.user))


# ----------------------------
# 🎯 MISSION MODEL
# ----------------------------
class Mission(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('active', 'Active'),
        ('completed', 'Completed'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)

    report = models.ForeignKey(
        CitizenReport,
        on_delete=models.CASCADE,
        related_name='missions',
        null=True,
        blank=True,
        help_text="Link to the citizen report that triggered this mission (optional)"
    )

    volunteer = models.ForeignKey(Volunteer, on_delete=models.SET_NULL, null=True, blank=True, related_name='missions')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-started_at']
        verbose_name = 'Mission'
        verbose_name_plural = 'Missions'

    def __str__(self):
        return f"{self.title} — {self.status}"
