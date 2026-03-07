from typing import Annotated

from motor.motor_asyncio import AsyncIOMotorClient


from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from starlette.responses import RedirectResponse

from funcs import Shortener

app = FastAPI()

templates = Jinja2Templates(directory="templates")

client = AsyncIOMotorClient("mongodb://admin:password@localhost:27017/")
shortener_db = client["url_shortener"]
urls_collection = shortener_db["urls"]
@app.get("/", response_class=HTMLResponse)
async def read_url_form(request: Request):
    return templates.TemplateResponse("url_form.html", {"request": request})


@app.post("/")
async def submit_url_form(long_url: Annotated[str, Form()]):
    short_url = await Shortener.submit_url_form(urls_collection, long_url)

    return {"message": f"Your original {long_url} is now available at http://127.0.0.1:8000/{short_url}"}


@app.get("/{short_url}")
async def url_redirect(short_url: str):
    final_urls_dict = await urls_collection.find_one({"short_url": short_url})
    if final_urls_dict:
        query_filter = {"short_url": short_url}
        await urls_collection.update_one(query_filter, {"$inc": {"counter_clicks": 1}})
        final_url = final_urls_dict.get("long_url")
        return RedirectResponse(final_url)
    else:
        return {"message": f"URL not found"}
