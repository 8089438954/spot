from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

# 1. USER SYSTEM (Normal vs Verified Vlogger)
class User(AbstractUser):
    is_vlogger = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=False) # Paid/Approved badge
    followers = models.ManyToManyField('self', symmetrical=False, related_name='following', blank=True)
    
    def __str__(self):
        return self.username

# 2. FOOD SPOTS
class FoodSpot(models.Model):
    creator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='food_spots')
    name = models.CharField(max_length=200)
    description = models.TextField()
    
    # Geolocation 
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    
    # Rating & Status
    rating = models.DecimalField(max_digits=3, decimal_places=1) # e.g. 4.5
    is_featured = models.BooleanField(default=False) # For Monetization Boost
    
    # Moderation System
    is_hidden = models.BooleanField(default=False) # Auto-hides if reports are high
    report_count = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} by {self.creator.username}"

# 3. MEDIA (Photos & Short Videos)
class SpotMedia(models.Model):
    spot = models.ForeignKey(FoodSpot, on_delete=models.CASCADE, related_name='media')
    image = models.ImageField(upload_to='spot_images/', null=True, blank=True)
    video = models.FileField(upload_to='spot_videos/', null=True, blank=True) # Will need file size validation later
    uploaded_at = models.DateTimeField(auto_now_add=True)

# 4. INTERACTIONS (Likes & Comments)
class Comment(models.Model):
    spot = models.ForeignKey(FoodSpot, related_name='comments', on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    # NEW: A rating out of 5 stars for this specific review
    rating = models.IntegerField(default=5, choices=[(i, str(i)) for i in range(1, 6)])
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.spot.name}"

class Like(models.Model):
    spot = models.ForeignKey(FoodSpot, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    
    class Meta:
        unique_together = ('spot', 'user') # Prevents double-liking

# 5. MODERATION & REPORTS (The 🚨 Important System)
class Report(models.Model):
    REPORT_REASONS = (
        ('fake', 'Fake Spot'),
        ('spam', 'Spam'),
        ('wrong_location', 'Wrong Location'),
        ('inappropriate', 'Inappropriate Content'),
    )
    
    spot = models.ForeignKey(FoodSpot, on_delete=models.CASCADE, related_name='reports')
    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    reason = models.CharField(max_length=20, choices=REPORT_REASONS)
    resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Auto-hide logic: if a spot gets too many reports, hide it.
        super().save(*args, **kwargs)
        if self.spot.reports.filter(resolved=False).count() >= 5: # Threshold of 5 reports
            self.spot.is_hidden = True
class Follow(models.Model):
    # We use custom related names to avoid clashing with your existing User model
    follower = models.ForeignKey(User, related_name='custom_following', on_delete=models.CASCADE)
    following = models.ForeignKey(User, related_name='custom_followers', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('follower', 'following')

    def __str__(self):
        return f"{self.follower.username} follows {self.following.username}"