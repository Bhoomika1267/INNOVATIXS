import json
from channels.generic.websocket import AsyncWebsocketConsumer

class AlertConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("alerts", self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("alerts", self.channel_name)

    async def alert_message(self, event):
        await self.send(text_data=json.dumps(event['data']))


class ReportConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add("reports", self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard("reports", self.channel_name)

    async def report_message(self, event):
        await self.send(text_data=json.dumps(event['data']))
