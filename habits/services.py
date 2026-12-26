import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)


def send_telegram_message(chat_id: str, text: str) -> bool:
    """Отправляет сообщение пользователю через Telegram Bot API."""
    token = settings.TELEGRAM_BOT_TOKEN
    if not token or not chat_id:
        return False

    base_url = "https://" + "api.telegram.org/bot"
    url = f"{base_url}{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": text}

    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        return True
    except requests.RequestException as exc:
        logger.error("Ошибка отправки сообщения в Telegram: %s", exc)
        return False
