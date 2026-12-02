"""Interfaces for source watching and publishing (Telegram session/bot pending)."""
class SourceWatcher:
    def poll(self):
        """Yield (SourceMessage, region) from source groups. Needs the 2nd Telegram account session + group list.
        The region of the source group MUST be passed to detect(msg, region)."""
        raise NotImplementedError("pending: source group list + Telegram session")

class Publisher:
    """Posts as a BOT that is admin of the destination group (forum/topics mode), into the right topic."""
    def payload(self, post, chat_ids=None):
        from .output import CHAT_IDS
        chat_ids = chat_ids or CHAT_IDS
        """Telegram sendMessage payload for an OutboundPost. chat_ids: {region: group chat id}."""
        if post.topic_id is None:
            raise ValueError(f"no topic id yet for {post.region}/{post.category}")
        return {"chat_id": chat_ids[post.region], "message_thread_id": post.topic_id,
                "text": post.text, "parse_mode": post.parse_mode, "disable_web_page_preview": False,
                "disable_notification": not post.loud}   # silent by default
    def publish(self, post, chat_ids):
        raise NotImplementedError("pending: bot token, 3 groups, authorization to publish")
