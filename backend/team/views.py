from django.shortcuts import render
from rest_framework import status
from rest_framework.response import Response
from rest_framework.generics import GenericAPIView
from team.serializers import TeamSerializer,TeamCreateSerializer
from rest_framework.permissions import AllowAny, IsAuthenticated
from core.pagination import CustomPagination
from team.models import Team
from django.core.cache import cache
from .tasks import send_email,employee_reg_email_send
from rest_framework.parsers import FormParser, MultiPartParser, JSONParser


# Create your views here.

class TeamView(GenericAPIView):
    pagination_class = CustomPagination
    parser_classes = [MultiPartParser,FormParser,JSONParser]

    def get_serializer_class(self):
        if self.request.method == "GET":
            return TeamSerializer
        return TeamCreateSerializer
    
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

        serializer = self.get_serializer(page, many=True, context = {"request":request})

        response = paginator.get_paginated_response(serializer.data)


        cache.set(key = f"Team {page_number}",
                  value = response.data,
                  timeout=300
                  )
        response["X-Cache"] = "MISS"

        task = send_email.delay(email="thejasps272@gmail.com", name="Thejas")
        
        return response


    def post(self,request):
        serializer = self.get_serializer(data=request.data, context = {"request":request})

        if serializer.is_valid():
            serializer.save()
            employee_reg_email_send.delay(first_name = serializer.data["first_name"], 
                                          last_name = serializer.data["last_name"],
                                          email = serializer.data["email"], 
                                          designation = serializer.data["designation"], 
                                          office_location = serializer.data["office_location"], 
                                          joining_date = serializer.data["joining_date"]
                                          )
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        

