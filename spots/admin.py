from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, FoodSpot, SpotMedia, Comment, Like, Report

# 1. USER MANAGEMENT DASHBOARD
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'is_vlogger', 'is_verified', 'is_active')
    list_filter = ('is_vlogger', 'is_verified', 'is_active')
    # Adds our custom fields to the admin edit page
    fieldsets = UserAdmin.fieldsets + (
        ('Food Finder Roles', {'fields': ('is_vlogger', 'is_verified', 'followers')}),
    )

# 2. MEDIA UPLOAD INSIDE THE SPOT
class SpotMediaInline(admin.TabularInline):
    model = SpotMedia
    extra = 1 # Allows uploading a photo right from the Food Spot page

# 3. FOOD SPOT MANAGEMENT DASHBOARD
class FoodSpotAdmin(admin.ModelAdmin):
    list_display = ('name', 'creator', 'rating', 'report_count', 'is_hidden', 'is_featured', 'created_at')
    list_filter = ('is_hidden', 'is_featured', 'rating')
    search_fields = ('name', 'description', 'creator__username')
    inlines = [SpotMediaInline]
    actions = ['mark_featured', 'hide_spots']

    # Custom Admin Actions (Bulk updates)
    def mark_featured(self, request, queryset):
        queryset.update(is_featured=True)
    mark_featured.short_description = "Mark selected spots as Featured 🌟"

    def hide_spots(self, request, queryset):
        queryset.update(is_hidden=True)
    hide_spots.short_description = "Hide selected spots 🙈"

# 4. REPORTS & MODERATION DASHBOARD 🚨
class ReportAdmin(admin.ModelAdmin):
    list_display = ('spot', 'reporter', 'reason', 'resolved', 'created_at')
    list_filter = ('reason', 'resolved')
    actions = ['mark_resolved']

    def mark_resolved(self, request, queryset):
        queryset.update(resolved=True)
    mark_resolved.short_description = "Mark selected reports as Resolved ✅"

# Registering everything so it shows up on the panel
admin.site.register(User, CustomUserAdmin)
admin.site.register(FoodSpot, FoodSpotAdmin)
admin.site.register(Report, ReportAdmin)
admin.site.register(Comment)
admin.site.register(Like)