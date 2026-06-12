from fastapi import APIRouter, BackgroundTasks
from fastapi import Request
from config import GWS_SECRET
from controllers.webhook_controller import process_webhook
from fastapi import HTTPException
import hmac
import hashlib
from verify_signature import verify_signature

webhooks_router= APIRouter()

@webhooks_router.post("/github")
async def handle_github_webhook(request: Request,background_tasks: BackgroundTasks):
    # print(request)
    body= await request.body()
    # print(body)
    signature=  request.headers.get('X-Hub-Signature-256','')
    print(signature)

    if not verify_signature(body,signature,GWS_SECRET):
        raise HTTPException(status_code=401, detail="Invalid signature")
    
    payload = await request.json()

    action = payload.get('action')

    print(action)

    if action not in ['opened', 'synchronize','reopened']:
        print("status: ignored")
        return {"status": "ignored"}

    background_tasks.add_task(process_webhook,payload)

    print("status: queued")
    return {
        'status': 'queued',
        'pr': payload['pull_request']['number'],
        'repo': payload['repository']['full_name']
    }