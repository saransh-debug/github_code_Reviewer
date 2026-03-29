from django.db import models
import uuid
# Create your models here.


    
class user_github_details(models.Model):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    github_username = models.CharField(max_length=255)
    github_reponame = models.CharField(max_length=255)
    github_pullrequestnumber = models.IntegerField()
    # code_correction = models.ForeignKey(outputmodel, on_delete=models.CASCADE, related_name='code_correction')
    def __str__(self):
        return self.github_username 
    
class outputmodel(models.Model):
    user = models.ForeignKey(user_github_details, on_delete=models.CASCADE, related_name='outputs')
    output = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"output  of - {self.user.github_reponame}"  # Display the first 50 characters of the output for better readability 
    
        
        