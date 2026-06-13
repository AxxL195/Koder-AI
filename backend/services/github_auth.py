import jwt
import time
from config import GITHUB_PRIVATE_KEY_PATH, GITHUB_APP_ID
import httpx

def generate_jwt():
    with open(GITHUB_PRIVATE_KEY_PATH, 'r') as f:
        private_key=f.read()
    
    now = int(time.time())
    
    payload = {
        'iat': now - 60,        # issued at (60 sec in the past, avoids clock drift issues)
        'exp': now + 600,       # expires in 10 minutes
        'iss': GITHUB_APP_ID    # issuer = your App ID
    }
    
    token = jwt.encode(payload, private_key, algorithm='RS256')
    return token


async def get_installation_token(installation_id: int) -> str:
    
    jwt_token = generate_jwt()
    
    headers = {
        'Authorization': f'Bearer {jwt_token}',
        'Accept': 'application/vnd.github+json'
    }
    
    url = f'https://api.github.com/app/installations/{installation_id}/access_tokens'
    
    async with httpx.AsyncClient() as client:
        response = await client.post(url, headers=headers)
        
        if response.status_code != 201:
            raise Exception(f'Failed to get installation token: {response.text}')
        
        data = response.json()
        return data['token']  # looks like "ghs_abc123..."


async def post_pr_review(
    repo_full_name: str,
    pr_number: int,
    commit_sha: str,
    review: dict,
    installation_token: str
):
    
    owner, repo = repo_full_name.split('/')
    
    url = f'https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/reviews'
    
    headers = {
        'Authorization': f'Bearer {installation_token}',
        'Accept': 'application/vnd.github+json'
    }
    
    # build the inline comments array
    comments = []
    for issue in review['issues']:
        comments.append({
            'path': issue['file_path'],       # which file
            'line': issue['line_number'],     # which line
            'body': f"**{issue['severity'].upper()} — {issue['category']}**\n\n{issue['comment']}"
        })
    
    # decide overall verdict
    has_critical = any(i['severity'] == 'critical' for i in review['issues'])
    event = 'REQUEST_CHANGES' if has_critical else 'COMMENT'
    
    body = {
        'commit_id': commit_sha,
        'body': f"## 🤖 AI Code Review\n\n{review['summary']}",
        'event': event,
        'comments': comments
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(url, headers=headers, json=body)
        
        if response.status_code != 200:
            raise Exception(f'Failed to post review: {response.status_code} {response.text}')
        
        return response.json()