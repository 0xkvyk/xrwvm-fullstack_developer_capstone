import requests
import os
import logging
from pathlib import Path
from dotenv import load_dotenv
from urllib.parse import quote

logger = logging.getLogger(__name__)

load_dotenv(Path(__file__).resolve().parent / ".env")

backend_url = os.getenv(
    'backend_url',
    default="http://localhost:3030"
)

sentiment_analyzer_url = os.getenv(
    'sentiment_analyzer_url',
    default="http://localhost:5050/"
)


def get_request(endpoint, **kwargs):
    request_url = backend_url.rstrip("/") + "/" + endpoint.lstrip("/")
    try:
        response = requests.get(request_url, params=kwargs, timeout=30)
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError) as error:
        logger.error("Backend request failed: %s", error)
        return None


def analyze_review_sentiments(text):
    request_url = sentiment_analyzer_url.rstrip("/") + "/analyze/" + quote(str(text), safe="")
    try:
        response = requests.get(request_url, timeout=60)
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError) as error:
        logger.error("Sentiment request failed: %s", error)
        return None


def post_review(data_dict):
    request_url = backend_url.rstrip("/") + "/insert_review"
    try:
        response = requests.post(request_url, json=data_dict, timeout=30)
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError) as error:
        logger.error("Review submission failed: %s", error)
        return None
