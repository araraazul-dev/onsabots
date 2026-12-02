"""watch -> detect -> dedupe -> convert -> format -> publish (dry-run by default)."""
import hashlib, json, os
from .detector import detect
from .formatter import format_post
from .converter import ConverterUnavailable

class Pipeline:
    def __init__(self, converter, publisher, state_path="state.json", dry_run=True, trust_source=None, thresholds=None):
        from .aliexpress_trust import NoTrustSource, Thresholds
        self.trust_source, self.thresholds = trust_source or NoTrustSource(), thresholds or Thresholds()
        self.converter, self.publisher = converter, publisher
        self.state_path, self.dry_run = state_path, dry_run
        self.seen = set(json.load(open(state_path))) if os.path.exists(state_path) else set()
        self.pending = []   # promos waiting for a converter

    def _key(self, p):
        return hashlib.sha1(f"{p.store}|{p.product_url.split('?')[0]}".encode()).hexdigest()

    def handle(self, msg, region=None):
        p = detect(msg, region)
        if not p:
            return "skip:not_promo"
        if p.store == "aliexpress":                 # her rule: AliExpress only from trusted stores, fail closed
            from .aliexpress_trust import evaluate
            res = evaluate(self.trust_source.lookup(p.product_url), self.thresholds, product=True)
            if not res.trusted:
                return "blocked:aliexpress_untrusted"
        k = self._key(p)
        if k in self.seen:
            return "skip:duplicate"
        try:
            link = self.converter.convert(p.store, p.product_url)
        except ConverterUnavailable:
            self.pending.append(p)      # queued; NEVER falls back to the source's link
            return "queued:no_converter"
        text = format_post(p, link)
        if not self.dry_run:
            self.publisher.publish(text)
        else:
            print("[DRY-RUN]\n" + text)
        self.seen.add(k)
        json.dump(sorted(self.seen), open(self.state_path, "w"))
        return "published" if not self.dry_run else "dry_run"
