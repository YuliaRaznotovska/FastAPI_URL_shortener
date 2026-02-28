import json
import random
import string
from typing import Annotated

import aiofiles
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from starlette.responses import RedirectResponse

app = FastAPI()

templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def read_url_form(request: Request):
    return templates.TemplateResponse("url_form.html", {"request": request})


@app.post("/")
async def submit_url_form(long_url: Annotated[str, Form()]):
    available_characters = string.ascii_letters + string.digits
    async with aiofiles.open("urls.json", "r") as f:
        final_urls_dict = json.loads(await f.read())
    short_url = ''.join(random.choices(available_characters, k=6))
    while short_url in final_urls_dict.values():
        short_url = ''.join(random.choices(available_characters, k=6))

    final_urls_dict[short_url] = long_url

    async with aiofiles.open("urls.json", "w") as f:
        await f.write(json.dumps(final_urls_dict))

    return {"message": f"Your original {long_url} is now available at http://127.0.0.1:8000/{short_url}"}


@app.get("/{short_url}")
async def url_redirect(short_url: str):
    async with aiofiles.open("urls.json", "r") as f:
        final_urls_dict = json.loads(await f.read())
        final_url = final_urls_dict.get(short_url)
        if final_url:
            return RedirectResponse(final_url)
        else:
            return {"message": f"URL not found"}
