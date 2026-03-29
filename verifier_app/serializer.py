from rest_framework import serializers
from .models import outputmodel, user_github_details

class outputmodelSerializer(serializers.ModelSerializer):
    class Meta:
        model = outputmodel
        fields = "__all__"
        
class user_github_detailsSerializer(serializers.ModelSerializer): 
    code_correction = outputmodelSerializer(read_only=True)
    
    class Meta:
        model = user_github_details
        fields = "__all__"