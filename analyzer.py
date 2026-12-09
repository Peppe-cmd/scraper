
import json
from datetime import datetime


def extract_public_data(page, username):

    data = page.evaluate("""() => {

        const getMeta = (selector) => {
            const element = document.querySelector(selector);
            return element ? element.content : null;
        };

        return {
            title: document.title,

            description: getMeta(
                'meta[name="description"]'
            ),

            image: getMeta(
                'meta[property="og:image"]'
            ),

            page_url: getMeta(
                'meta[property="og:url"]'
            ),

            og_title: getMeta(
                'meta[property="og:title"]'
            ),

            og_description: getMeta(
                'meta[property="og:description"]'
            ),

            canonical: document.querySelector(
                'link[rel="canonical"]'
            )?.href || null
        };
    }""")

    return {
        "username": username,
        "profile_url": f"https://www.instagram.com/{username}/",
        "collected_at": datetime.now().isoformat(),
        "public_data": data,
        "availability": {
            "followers": "not_verified",
            "following": "not_verified",
            "posts": "not_verified",
            "post_statistics": "not_verified"
        }
    }
