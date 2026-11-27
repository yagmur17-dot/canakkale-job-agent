"""İş ilanı kaynakları. Her kaynak ayrı bir modüldür ve `BaseCollector`'dan türer."""

from agent.collectors.base import BaseCollector
from agent.collectors.http import PoliteHttpClient, RobotsDisallowedError
from agent.collectors.registry import available_collectors, get_collector, register

__all__ = [
    "BaseCollector",
    "PoliteHttpClient",
    "RobotsDisallowedError",
    "available_collectors",
    "get_collector",
    "register",
]
