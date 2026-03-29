from groq import Groq
import base64
import requests
import os
from dotenv import load_dotenv
from .models import outputmodel, user_github_details
from .serializer import outputmodelSerializer, user_github_detailsSerializer

# Load environment variables
load_dotenv()

class github_code_review:
  def __init__(self ,uuid , username , repo_name , pr_val , token = None  ):
    self.uuid = uuid
    self.username = username 
    self.repo_name = repo_name
    self.pr_val = pr_val
    self.token = token
    
  def main_data_fetcher(self):
    repo_data = self.get_repo_data()
    user = user_github_details.objects.get(uuid=self.uuid)
    
    for data in repo_data:
      filepath = data['filename']
      if '.pyc' in  filepath:
        continue
      file_content = self.fetch_filecontent(filepath)
      _raw_content = self.decode_to_base64(file_content['content'])
      self.code_reviewer(_raw_content, user=user)
  
  def save_output(self, output, user):
    outputmodel.objects.create(output=output, user=user)
      
    
  def get_repo_data(self):
    
      url = f"https://api.github.com/repos/{self.username}/{self.repo_name}/pulls/{self.pr_val}/files"
      header = {
        "Authorization": f"token {self.token}"} if self.token else {}
      
      response = requests.get(url , headers=header)
      if response.status_code == 403:
          remaining = response.headers.get('X-RateLimit-Remaining', 'unknown')
          reset_time = response.headers.get('X-RateLimit-Reset', 'unknown')
          raise Exception(f"GitHub API rate limit exceeded. Remaining requests: {remaining}. Reset time: {reset_time}. Make sure to use a valid GITHUB_TOKEN.")
      response.raise_for_status()
      return (response.json())
    
  def fetch_filecontent(self , filepath):
    url = f"https://api.github.com/repos/{self.username}/{self.repo_name}/contents/{filepath}"
    header = {"Authorization": f"token {self.token}"} if self.token else {} 
      
    response = requests.get(url , headers=header)
    response.raise_for_status()
    return (response.json())
  
  def decode_to_base64(self , base64_content):
    return base64.b64decode(base64_content).decode()

  
  def code_reviewer(self, raw_code, user=None):
    
    prompt = """
          You are a professional code reviewer.

          Analyze the given code and return the response strictly in JSON format.

          Things you must check:
          - errors in the code
          - possible upgrades
          - optimization suggestions
          - improved code if required

          things that you must take care of -
          - only json response 
          - no regular messages , maintain json response strictly
          - no other string and simple kind of code will be accepted 
          - just give the output in the json format 


          Return ONLY valid JSON in the following structure:

          {{
            "errors": [
              {{
                "line_number": <line_number>,
                "change_type": "error | optimization | upgrade | suggestion",
                "issue": "<describe the problem>",
                "correction": "<corrected code snippet>"
              }}
            ]
          }}
          """+raw_code

    groq_api_key = os.getenv('GROQ_API_KEY')
    if not groq_api_key:
        raise ValueError("GROQ_API_KEY environment variable not set")
    client = Groq(api_key=groq_api_key)
    completion = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
        {
            "role": "user",
            "content": f"{prompt}"
        }
        
        ],
        temperature=2,
        stream = True
        )
    full_response = ""
    for chunk in completion:
      if chunk.choices[0].delta.content:
        full_response += chunk.choices[0].delta.content
        
    print(full_response)
    
    if user:
      self.save_output(full_response, user)
    else:
      user = user_github_details.objects.get(uuid=self.uuid)
      self.save_output(full_response, user)
    
    return full_response

    
    
    
    
# para = github_code_review("saransh-debug","REST_API-EXCEL_DASHBOARD_WTIH_RATE_LIMITER",1)
# data = para.main_data_fetcher()
# print(data)



  

