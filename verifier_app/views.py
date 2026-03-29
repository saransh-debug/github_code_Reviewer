from django.shortcuts import render
from .models import outputmodel, user_github_details
from .serializer import outputmodelSerializer, user_github_detailsSerializer
from rest_framework.viewsets import ModelViewSet
from rest_framework.views import APIView
from .llm_model import github_code_review
from .tasks import github_analysis
from django.http import JsonResponse
from .redis_ratelimiter import RedisRateLimiter
from rest_framework.decorators import action
from rest_framework.response import Response
# Create your views here.


class OutputModelViewSet(ModelViewSet):
    queryset = outputmodel.objects.all()
    serializer_class = outputmodelSerializer
    
    @action(detail=False , methods=['get'])
    def latest(self , request ):
        uuid = request.query_params.get('uuid')
        print(uuid)
        user = outputmodel.objects.filter(user__uuid = uuid)
        print(user)
        data = user_github_details.objects.filter(uuid = uuid)
        print(data[0])

        if user.exists():
            latest = user.order_by('-created_at').first()

            return Response({
                "data": latest.output
            })

        return Response({"data": None})
        
    
     
    
class UserGithubDetailsViewSet(ModelViewSet):
    queryset = user_github_details.objects.all()
    serializer_class = user_github_detailsSerializer

    # @RedisRateLimiter(1 , 60)
    def create(self, request, *args, **kwargs):
        data = request.data
        
        # Save github_token before serializer overwrites data
        github_token = data.get('github_token')
        
        serializer = user_github_detailsSerializer(data= data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        
        data = serializer.data
        
        uuid = data['uuid']
        username = data['github_username']
        repo_name = data['github_reponame']
        pr_number = data['github_pullrequestnumber']
        
        print(github_token)
        # Replace with your actual GitHub token or fetch from environment variables
        if not github_token:
            raise ValueError("GITHUB_TOKEN environment variable not set. GitHub API will rate limit without authentication.")
        
        # github_analysis.delay( uuid,username, repo_name, pr_number, github_token)
        # return super().create(request, *args, **kwargs)
        github_code_review(uuid,username, repo_name, pr_number, github_token).main_data_fetcher()
        return Response(
            {
                "message":"data created successfully"
            }
        )
def homepage(request):
    return render(request , "home.html")

