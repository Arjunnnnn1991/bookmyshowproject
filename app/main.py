from fastapi import FastAPI

from .routers import auth, bookings, catalog, moderation, user

app = FastAPI(title="BookMyShow API")

app.include_router(auth.router)
app.include_router(user.router)
app.include_router(catalog.router)
app.include_router(moderation.router)
app.include_router(bookings.router)


@app.get("/")
def root():
    return {"status": "ok"}

from app.redis_client import r

@app.get('/redis')
async def check_redis():
    return {'redis': await r.ping()}