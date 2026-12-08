from django.shortcuts import render
from rest_framework import status
from rest_framework.response import Response
from rest_framework.generics import GenericAPIView
from team.serializers import TeamSerializer
from rest_framework.permissions import AllowAny, IsAuthenticated
from core.pagination import CustomPagination
from team.models import Team
from django.core.cache import cache
from .tasks import send_email

# Create your views here.

class TeamView(GenericAPIView):
    pagination_class = CustomPagination
    serializer_class = TeamSerializer
    permission_classes = [AllowAny]
    queryset = Team.objects.prefetch_related("skills").filter(is_published=True).order_by('-created_at').all()

    def get(self,request): 
        
        paginator = self.pagination_class()

        page_number = request.query_params.get("page",1)
        cache_key = f"Team {page_number}"

        cached_data = cache.get(key=cache_key)

        if cached_data is not None:
            send_email.delay(email="thejasps272@gmail.com", name="Thejas")
            response = Response(cached_data, status=status.HTTP_200_OK)
            response["X-Cache"] = "HIT"
            
            return response


        page = paginator.paginate_queryset(self.queryset,request)

        serializer = self.serializer_class(page, many=True, context = {"request":request})

        response = paginator.get_paginated_response(serializer.data)


        cache.set(key = f"Team {page_number}",
                  value = response.data,
                  timeout=300
                  )
        response["X-Cache"] = "MISS"

        task = send_email.delay(email="thejasps272@gmail.com", name="Thejas")
        
        return response



        

