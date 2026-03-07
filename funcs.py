import random
import string


class Shortener():
    @staticmethod
    async def submit_url_form(urls_collection, long_url: str, user_id: int = None):
        available_characters = string.ascii_letters + string.digits
        short_url = ''.join(random.choices(available_characters, k=6))

        while await urls_collection.find_one({"short_url": short_url}):
            short_url = ''.join(random.choices(available_characters, k=6))
        final_document = {"short_url": short_url, "long_url": long_url, "counter_clicks": 0, "user_id": user_id}
        await urls_collection.insert_one(final_document)
        return short_url
