import os
from telebot.async_telebot import AsyncTeleBot

from motor.motor_asyncio import AsyncIOMotorClient

from funcs import Shortener

client = AsyncIOMotorClient("mongodb://admin:password@localhost:27017/")
shortener_db = client["url_shortener"]
urls_collection = shortener_db["urls"]

bot = AsyncTeleBot(os.environ.get("BOT_TOKEN"))


@bot.message_handler(commands=["start", "help"])
async def send_welcome(message):
    await bot.send_message(message.chat.id, "Welcome to the URL Shortener Bot! Send a short link to get the original URL.")


@bot.message_handler(commands=["my_urls"])
async def send_stats(message):
    user_id = message.from_user.id
    user_stats = await urls_collection.find({"user_id": user_id}).to_list()
    user_text = f"Your urls:\n" + "".join([f"{itm.get('long_url')} -> {itm.get('counter_clicks')}\n" for itm in user_stats])
    await bot.reply_to(message, user_text)


@bot.message_handler(func=lambda message: True)
async def process_text_message(message):
    user_id = message.from_user.id
    message_text = message.text
    short_url_dict = await urls_collection.find_one({"user_id": user_id, "short_url": message_text})
    if short_url_dict:
        long_url = short_url_dict.get("long_url")
        await bot.send_message(message.chat.id, f"Your {message_text} redirects to {long_url}")
    elif message_text.startswith("http"):
        short_url = await Shortener.submit_url_form(urls_collection, message.text, message.from_user.id)
        await bot.send_message(message.chat.id, f"Your original {message.text} is now available at http://127.0.0.1:8000/{short_url}")
    else:
        await bot.send_message(message.chat.id, "Please send a valid URL or short URL")




if __name__ == '__main__':
    import asyncio
    asyncio.run(bot.polling())
