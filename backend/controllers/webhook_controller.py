from fastapi import HTTPException
from services.ai_service import review_diff
import httpx

async def process_webhook(payload:dict):
    action = payload['action']

    pr_number=payload['pull_request']['number']
    pr_title= payload['pull_request']['title']
    diff_url= payload['pull_request']['diff_url']
    commit_sha= payload['pull_request']['head']['sha']

    repo_name= payload['repository']['full_name']

    diff_text= await fetch_diff(diff_url)

    print(f'Diff fetched — {len(diff_text)} characters')

    review = await review_diff(diff_text, repo_name, pr_number)
        
    print(f'Review complete — {len(review["issues"])} issues found')

    print(review)
   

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
    
