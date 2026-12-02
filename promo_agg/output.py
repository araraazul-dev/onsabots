"""Every post leaves as a routed message: text + parse_mode + category/topic for the publisher."""
from dataclasses import dataclass
from typing import Optional
from .categories import REGISTRY, DEFAULT_KEY
from .formatter import PARSE_MODE

from .categories import BR_TOPIC_IDS, BR_CHAT_ID, US_TOPIC_IDS, UK_TOPIC_IDS
TOPIC_IDS = {('br', k): v for k, v in BR_TOPIC_IDS.items()}   # (region, category) -> topic id
TOPIC_IDS.update({('us', k): v for k, v in US_TOPIC_IDS.items() if v is not None})
TOPIC_IDS.update({('uk', k): v for k, v in UK_TOPIC_IDS.items() if v is not None})
CHAT_IDS = {'br': BR_CHAT_ID}

@dataclass
class OutboundPost:
    text: str
    category: str
    topic_name: str
    topic_id: Optional[int]
    region: str = "br"
    parse_mode: str = PARSE_MODE
    loud: bool = False          # default SILENT; only top offers notify

def route(text, category, region="br"):
    c = REGISTRY.get(category, REGISTRY[DEFAULT_KEY])
    from . import regions
    if category not in regions.get(region).categories:
        category = DEFAULT_KEY if DEFAULT_KEY in regions.get(region).categories else category
        c = REGISTRY[category]
    # topic ids are per group: map (region, category) -> id once groups exist
    return OutboundPost(text, c.key, c.topic_name, TOPIC_IDS.get((region, c.key)), region=region)

def route_recap(text, category, region="br"):
    """Savings recaps (quinzenal/mensal/trimestral/semestral/anual) ALWAYS notify (her rule 47567365): loud=True, never silent.
    They bypass the NotificationPlanner (no score, no hold, not counted against the 3-5 loud/day cap); only the post time is free."""
    p = route(text, category, region); p.loud = True
    return p
