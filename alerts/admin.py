from django.contrib import admin
from .models import Alert, CitizenReport, Resource, Volunteer, Mission


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'address', 'level', 'status', 'credibility_score', 'radius', 'created_at', 'updated_at')
    list_filter = ('level', 'status',)
    search_fields = ('title', 'description', 'source', 'address')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)
    list_per_page = 25


@admin.register(CitizenReport)
class CitizenReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'phone', 'short_message', 'verified', 'created_at')
    list_filter = ('verified',)
    search_fields = ('name', 'phone', 'message')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
    list_per_page = 25

    def short_message(self, obj):
        if not obj.message:
            return "(no message)"
        return (obj.message[:80] + '...') if len(obj.message) > 80 else obj.message
    short_message.short_description = 'Message'


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'get_type_display_admin', 'contact', 'available', 'updated_at')
    list_filter = ('type', 'available',)
    search_fields = ('name', 'contact')
    readonly_fields = ('updated_at',)
    ordering = ('name',)
    list_per_page = 25

    def get_type_display_admin(self, obj):
        return obj.get_type_display()
    get_type_display_admin.short_description = 'Type'


@admin.register(Volunteer)
class VolunteerAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'phone', 'location', 'available', 'joined_at')
    list_filter = ('available',)
    search_fields = ('user__username', 'phone', 'location', 'skills')
    readonly_fields = ('joined_at',)
    ordering = ('user__username',)
    list_per_page = 25


@admin.register(Mission)
class MissionAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'status', 'volunteer', 'report', 'started_at', 'completed_at')
    list_filter = ('status',)
    search_fields = ('title', 'description', 'report__message', 'volunteer__user__username')
    readonly_fields = ('started_at',)
    ordering = ('-started_at',)
    list_per_page = 25
