from celery import shared_task
# from .models import user_github_details
from .llm_model import github_code_review
from .models import user_github_details , outputmodel
@shared_task
def github_analysis(uuid ,username, repo_name, pr_number , github_token):
    try:
        print(f"Starting github_analysis task for {username}/{repo_name} PR #{pr_number}")
        print("UUID received:", uuid)
        
        _call = github_code_review(uuid , username , repo_name , pr_number , github_token)
        _call.main_data_fetcher()
    except Exception as e:
        print(f"Error in github_analysis task: {e}")