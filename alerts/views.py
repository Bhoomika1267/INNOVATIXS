from django.shortcuts import render, get_object_or_404
from rest_framework import generics
from .models import Alert, Resource, CitizenReport, Volunteer, Mission
from .serializers import (
    AlertSerializer, ResourceSerializer, CitizenReportSerializer,
    VolunteerSerializer, MissionSerializer
)
from .utils import credibility_score
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db.models import Count, Q
import json
from datetime import timedelta
from django.db.models.functions import TruncDate

# ----- Pages -----
def index(request):
    return render(request, 'alerts/index.html')

def dashboard(request):
    return render(request, 'alerts/dashboard.html')

def volunteer_panel(request):
    return render(request, 'alerts/volunteer_panel.html')

def analytics(request):
    return render(request, 'alerts/analytics.html')

# ----- API Views -----
class AlertListCreate(generics.ListCreateAPIView):
    serializer_class = AlertSerializer

    def get_queryset(self):
        qs = Alert.objects.order_by('-created_at')
        level = self.request.GET.get('level')
        source = self.request.GET.get('source')
        q = self.request.GET.get('q')
        days = self.request.GET.get('days')
        if level:
            qs = qs.filter(level=level)
        if source:
            qs = qs.filter(source=source)
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
        if days:
            try:
                days_i = int(days)
                start = timezone.now() - timedelta(days=days_i)
                qs = qs.filter(created_at__gte=start)
            except:
                pass
        return qs[:1000]

class ResourceList(generics.ListAPIView):
    queryset = Resource.objects.all()
    serializer_class = ResourceSerializer

class ReportCreate(generics.CreateAPIView):
    queryset = CitizenReport.objects.all()
    serializer_class = CitizenReportSerializer

class VolunteerList(generics.ListAPIView):
    queryset = Volunteer.objects.select_related('user').all()
    serializer_class = VolunteerSerializer

class MissionCreate(generics.ListCreateAPIView):
    queryset = Mission.objects.all()
    serializer_class = MissionSerializer

# ----- Small action endpoints -----
@csrf_exempt
def accept_mission(request):
    if request.method != 'POST': return JsonResponse({'error':'POST required'}, status=400)
    data = json.loads(request.body)
    mission_id = data.get('mission_id'); volunteer_id = data.get('volunteer_id')
    if not mission_id or not volunteer_id: return JsonResponse({'error':'mission_id & volunteer_id required'}, status=400)
    m = get_object_or_404(Mission, id=mission_id)
    vol = get_object_or_404(Volunteer, id=volunteer_id)
    m.volunteer = vol
    m.status = 'active'
    m.save()
    return JsonResponse({'ok': True, 'mission_id': m.id})

@csrf_exempt
def verify_report(request):
    if request.method != 'POST': return JsonResponse({'error':'POST required'}, status=400)
    data = json.loads(request.body)
    report_id = data.get('report_id'); verified = data.get('verified', True)
    if not report_id: return JsonResponse({'error':'report_id required'}, status=400)
    rpt = get_object_or_404(CitizenReport, id=report_id)
    rpt.verified = bool(verified)
    if rpt.verified:
        rpt.credibility_score = min(1.0, (rpt.credibility_score or 0.0) + 0.3)
    rpt.save()
    return JsonResponse({'ok': True})

@csrf_exempt
def create_mission_for_report(request):
    if request.method != 'POST': return JsonResponse({'error':'POST required'}, status=400)
    data = json.loads(request.body)
    report_id = data.get('report_id')
    title = data.get('title', 'Respond to report'); notes = data.get('notes', '')
    if not report_id: return JsonResponse({'error':'report_id required'}, status=400)
    rpt = get_object_or_404(CitizenReport, id=report_id)
    mission = Mission.objects.create(title=title, report=rpt)
    return JsonResponse({'ok': True, 'mission_id': mission.id})

@csrf_exempt
def score_text(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)
    try:
        data = json.loads(request.body)
    except Exception:
        return JsonResponse({'error': 'invalid json'}, status=400)

    text = data.get('text', '') or ''
    has_media = bool(data.get('has_media', False))
    geotag = bool(data.get('geotag', False))
    user_rep = float(data.get('user_reputation', 0.5) or 0.5)

    try:
        score = credibility_score(text=text, has_media=has_media, geotag=geotag, user_reputation=user_rep)
    except Exception:
        score = round(min(1.0, 0.3 + (0.25 if has_media else 0) + (0.2 if geotag else 0) + (user_rep * 0.2)), 2)

    return JsonResponse({'score': score})

# ----- Analytics helpers -----
def stats_response(data): return JsonResponse(data)

def alerts_by_day(request):
    try:
        days = int(request.GET.get('days', 14))
        if days <= 0 or days > 365: days = 14
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=days-1)
        qs = Alert.objects.filter(created_at__date__gte=start_date, created_at__date__lte=end_date).values_list('created_at', flat=True)
        counts={}
        for dt in qs:
            d = dt.date().isoformat(); counts[d] = counts.get(d,0)+1
        labels=[]; data=[]
        for i in range(days):
            d = (start_date + timedelta(days=i)).isoformat()
            labels.append(d); data.append(counts.get(d,0))
        return stats_response({'labels': labels, 'data': data})
    except Exception as e:
        return JsonResponse({'error':'alerts_by_day failed', 'message': str(e)}, status=500)

def alerts_by_level(request):
    qs = Alert.objects.values('level').annotate(count=Count('id'))
    level_map = {'info':0,'warn':0,'crit':0}
    for entry in qs: level_map[entry['level']] = entry['count']
    return stats_response({'labels': list(level_map.keys()), 'data': list(level_map.values())})

def reports_by_day(request):
    try:
        days = int(request.GET.get('days', 14))
        if days <= 0 or days > 365: days = 14
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=days-1)
        qs = (CitizenReport.objects.filter(created_at__date__gte=start_date, created_at__date__lte=end_date)
              .annotate(day=TruncDate('created_at')).values('day').annotate(count=Count('id')).order_by('day'))
        counts = {str(e['day']): e['count'] for e in qs}
        labels=[]; data=[]
        for i in range(days):
            d = (start_date + timedelta(days=i)).isoformat()
            labels.append(d); data.append(counts.get(d,0))
        return stats_response({'labels': labels, 'data': data})
    except Exception as e:
        return JsonResponse({'error':'reports_by_day failed', 'message': str(e)}, status=500)

def resources_by_type(request):
    qs = Resource.objects.values('type').annotate(count=Count('id')).order_by('-count')
    labels = [entry['type'] or 'Unknown' for entry in qs]; data = [entry['count'] for entry in qs]
    return stats_response({'labels': labels, 'data': data})
