# create_demo_data.py
from alerts.models import Alert, CitizenReport, Resource, Volunteer, Mission
from django.contrib.auth.models import User
from django.utils import timezone
from random import uniform, choice, randint
from datetime import timedelta

now = timezone.now()

# Clear old data
Alert.objects.all().delete()
CitizenReport.objects.all().delete()
Resource.objects.all().delete()

# Create some demo resources
Resource.objects.create(name='Fire Dept A', type='fire', contact='101', lat=12.97, lon=77.59)
Resource.objects.create(name='Hospital X', type='medical', contact='102', lat=13.03, lon=77.58)

# Create sample citizen reports
for i in range(15):
    r = CitizenReport.objects.create(
        name=f'User{i}',
        message=f'Demo incident {i}',
        lat=12.9 + uniform(-0.1, 0.1),
        lon=77.5 + uniform(-0.1, 0.1),
        credibility_score=round(uniform(0.3, 0.9), 2)
    )
    # randomly adjust time to look realistic
    r.created_at = now - timedelta(days=randint(0, 7))
    r.save()

# Create some sample missions
for r in CitizenReport.objects.all()[:5]:
    Mission.objects.create(title='Respond to report', report=r)

print('✅ Demo data created successfully!')
