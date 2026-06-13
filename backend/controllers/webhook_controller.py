from fastapi import HTTPException
from services.ai_service import review_diff
from services.github_auth import get_installation_token
from services.github_auth import  post_pr_review
import httpx

async def process_webhook(payload:dict):
    repo            = payload['repository']['full_name']
    pr_number       = payload['pull_request']['number']
    diff_url        = payload['pull_request']['diff_url']
    commit_sha      = payload['pull_request']['head']['sha']
    installation_id = payload['installation']['id']
    
    print(f'Processing PR #{pr_number} in {repo}')
    
    # 1. get a token to act as your app for this installation
    token = await get_installation_token(installation_id)
    
    # 2. fetch the diff (use token — works for private repos too)
    diff_text = await fetch_diff(diff_url, token)
    
    # 3. send to Gemini
    review = await review_diff(diff_text, repo, pr_number)
    print(f'Found {len(review["issues"])} issues')
    
    # 4. post results back to GitHub
    if review['issues']:
        result = await post_pr_review(repo, pr_number, commit_sha, review, token)
        print('Review posted to GitHub ✓')
    else:
        print('No issues found — skipping review post')
   

#fetching the diff details

async def fetch_diff(diff_url:str, installation_token: str = None)->str:
    print(diff_url)
    headers={
        'Accept': 'application/vnd.github.v3.diff',
    }

    if installation_token:
        headers['Authorization'] = f'Bearer {installation_token}'
    
    async with httpx.AsyncClient(follow_redirects=True) as client:
        response = await client.get(diff_url,headers=headers)

        if response.status_code== 200:
            return response.text
            
        elif response.status_code==400:
            raise Exception('DIFF not found - repo may be private, check token')
        
        elif response.status_code == 401:
            raise Exception('Unauthorized - invalid or expired token')
        
        else:
            raise Exception(f'Github returned { response.status_code}')
    
