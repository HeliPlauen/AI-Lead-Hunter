from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Lead
from .serializers import LeadSerializer
from .tasks import run_lead_hunting_pipeline


class LeadListView(generics.ListAPIView):
    """
    Повертає список лідів (можна фільтрувати: ?status=qualified або ?min_score=7)
    """
    serializer_class = LeadSerializer

    def get_queryset(self):
        queryset = Lead.objects.all()
        status_param = self.request.query_params.get("status")
        min_score = self.request.query_params.get("min_score")
        if status_param:
            queryset = queryset.filter(status=status_param)
        if min_score and min_score.isdigit():
            queryset = queryset.filter(ai_score__gte=int(min_score))
        return queryset


class TriggerHuntView(APIView):
    """
    Запускає фонову таску пошуку лідів через API
    """
    def post(self, request):
        limit = int(request.data.get("limit", 5))
        task = run_lead_hunting_pipeline.delay(limit=limit)
        return Response(
            {"message": "Lead hunting pipeline started", "task_id": task.id},
            status=status.HTTP_202_ACCEPTED,
        )
