from fastapi import FastAPI
from routes.webhooks import webhooks_router

app = FastAPI()

@app.get("/")
def greet () :
    return "this is server"

app.include_router(webhooks_router, prefix='/api/v1/webhooks')
