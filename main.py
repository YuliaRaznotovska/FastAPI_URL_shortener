import json
import random
import string
from typing import Annotated
import pymongo

import aiofiles
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from starlette.responses import RedirectResponse

app = FastAPI()

templates = Jinja2Templates(directory="templates")

client = pymongo.AsyncMongoClient("mongodb://admin:password@localhost:27017/")
shortener_db = client["url_shortener"]
urls_collection = shortener_db["urls"]
@app.get("/", response_class=HTMLResponse)
async def read_url_form(request: Request):
    return templates.TemplateResponse("url_form.html", {"request": request})


@app.post("/")
async def submit_url_form(long_url: Annotated[str, Form()]):
    available_characters = string.ascii_letters + string.digits
    short_url = ''.join(random.choices(available_characters, k=6))

    while await urls_collection.find_one({"short_url": short_url}):
        short_url = ''.join(random.choices(available_characters, k=6))
    final_document = {"short_url": short_url, "long_url": long_url, "counter_clicks": 0}
    await urls_collection.insert_one(final_document)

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
