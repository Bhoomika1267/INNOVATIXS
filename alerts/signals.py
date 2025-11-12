from django.db.models.signals import post_save
from django.dispatch import receiver
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import Alert, CitizenReport
from .serializers import AlertSerializer, CitizenReportSerializer

@receiver(post_save, sender=Alert)
def broadcast_alert(sender, instance, created, **kwargs):
    if created:
        channel_layer = get_channel_layer()
        data = AlertSerializer(instance).data
        async_to_sync(channel_layer.group_send)("alerts", {"type":"alert_message", "data": data})

@receiver(post_save, sender=CitizenReport)
def broadcast_report(sender, instance, created, **kwargs):
    if created:
        channel_layer = get_channel_layer()
        data = CitizenReportSerializer(instance).data
        async_to_sync(channel_layer.group_send)("reports", {"type":"report_message", "data": data})
