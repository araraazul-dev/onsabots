"""Notification policy. Default = silent (disable_notification=true). 3-5 loud posts/day per group, never more than 5.
Loud posts prefer peak windows (group's timezone); exceptional scores break through anytime; good-not-great wait for the next window.
All numbers are per-region config (NotifyConfig) and are my starting guesses, to tune with her."""
import heapq, itertools
from dataclasses import dataclass, field
from datetime import datetime, time, timedelta
from zoneinfo import ZoneInfo

@dataclass
class NotifyConfig:
    timezone: str
    peak_windows: list                 # [(start "HH:MM", end "HH:MM")] local time
    daily_loud_max: int = 5            # hard cap, never exceeded (exceptional posts count too)
    daily_loud_target_min: int = 3     # aim; if the day is weak we send fewer
    top_threshold: float = 60          # score to be a loud candidate
    exceptional_threshold: float = 90  # "out of the curve": loud immediately, any hour
    relaxed_threshold: float = 45      # used only in the last window of the day to reach target_min
    max_hold_minutes: int = 360        # a held post older than this goes out silently
    quiet_hours: tuple = ("00:00", "07:00")  # no loud posts here except exceptional

NOTIFY = {
    "br": NotifyConfig("America/Sao_Paulo", [("11:30", "13:30"), ("19:00", "22:00")]),
    "uk": NotifyConfig("Europe/London", [("12:00", "14:00"), ("18:30", "21:30")]),
    "us": NotifyConfig("America/New_York", [("12:00", "14:00"), ("18:30", "21:30")]),  # US spans zones: decide with her
}

@dataclass
class OfferScore:
    discount_pct: float = 0
    at_historical_low: bool = False    # from PriceWatch history
    drop_vs_last_pct: float = 0        # PriceWatch drop since last check
    suspected_price_error: bool = False
    watch_boost: float = 0             # from watchlist.Watchlist.match (her interests)

def score(o: OfferScore, w=None):
    """0-100. Weights are starting guesses."""
    w = w or {"discount": 1.0, "discount_cap": 60, "hist_low": 20, "drop": 0.5, "drop_cap": 20, "price_error": 45}
    s = min(o.discount_pct * w["discount"], w["discount_cap"])
    s += w["hist_low"] if o.at_historical_low else 0
    s += min(o.drop_vs_last_pct * w["drop"], w["drop_cap"])
    s += w["price_error"] if o.suspected_price_error else 0
    s += o.watch_boost
    return min(100.0, s)

def suspect_price_error(price, reference_price, ratio=0.3):
    """Flag when the price is below ratio * the reference (e.g. highest seen). Needs PriceWatch history."""
    return bool(price and reference_price and price <= reference_price * ratio)

def _t(s):
    h, m = map(int, s.split(":"))
    return time(h, m)

class NotificationPlanner:
    def __init__(self, cfg: NotifyConfig):
        self.cfg, self.tz = cfg, ZoneInfo(cfg.timezone)
        self.day, self.loud_count = None, 0
        self._q, self._n = [], itertools.count()   # held: (-score, n, post, held_since)

    def _local(self, now):
        return now.astimezone(self.tz)

    def _roll(self, now):
        d = self._local(now).date()
        if d != self.day:
            self.day, self.loud_count = d, 0

    def in_peak(self, now):
        t = self._local(now).time()
        return any(_t(a) <= t < _t(b) for a, b in self.cfg.peak_windows)

    def in_quiet(self, now):
        a, b = map(_t, self.cfg.quiet_hours)
        t = self._local(now).time()
        return (a <= t < b) if a < b else (t >= a or t < b)

    def in_last_window(self, now):
        a, b = max(self.cfg.peak_windows, key=lambda w: _t(w[0]))
        return _t(a) <= self._local(now).time() < _t(b)

    def _budget(self):
        return self.cfg.daily_loud_max - self.loud_count

    def decide(self, post, sc, now):
        """Return 'loud' | 'silent' | 'held'. 'held' means do not publish yet (kept in queue)."""
        self._roll(now)
        c = self.cfg
        if sc < (c.relaxed_threshold if self.in_last_window(now) and self.loud_count < c.daily_loud_target_min else c.top_threshold):
            return "silent"
        if self._budget() <= 0:
            return "silent"
        if sc >= c.exceptional_threshold:
            self.loud_count += 1
            return "loud"
        if self.in_peak(now) and not self.in_quiet(now):
            self.loud_count += 1
            return "loud"
        heapq.heappush(self._q, (-sc, next(self._n), post, now))
        return "held"

    def tick(self, now):
        """Call periodically. Returns [(post, 'loud'|'silent')] to publish now from the held queue."""
        self._roll(now)
        out, keep = [], []
        while self._q:
            neg, n, post, since = heapq.heappop(self._q)
            if now - since > timedelta(minutes=self.cfg.max_hold_minutes):
                out.append((post, "silent"))          # too old: publish silently, never lost
            elif self.in_peak(now) and not self.in_quiet(now) and self._budget() > 0:
                self.loud_count += 1
                out.append((post, "loud"))
            else:
                keep.append((neg, n, post, since))
        for k in keep:
            heapq.heappush(self._q, k)
        return out
