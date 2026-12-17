"""Unit tests for parallel Web Push batch dispatch."""
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from send_push import send_web_push_batch  # noqa: E402


def _sub(idx: int) -> dict:
    return {
        "id": f"s{idx}",
        "endpoint": f"https://fcm.example/send/{idx}",
        "keys": {"p256dh": "k1", "auth": "k2"},
    }


def test_send_web_push_batch_parallel_and_prunes_dead_endpoints():
    subs = [_sub(i) for i in range(6)] + [{"endpoint": "https://invalid", "keys": {}}]
    lock = threading.Lock()
    active = 0
    max_active = 0

    def fake_webpush(subscription_info, data, vapid_private_key, vapid_claims, ttl):
        nonlocal active, max_active
        with lock:
            active += 1
            max_active = max(max_active, active)
        time.sleep(0.03)
        with lock:
            active -= 1
        ep = subscription_info["endpoint"]
        if ep.endswith("/2") or ep.endswith("/4"):
            err = RuntimeError("gone")
            err.response = SimpleNamespace(status_code=410)
            raise err

    sent, dead = send_web_push_batch(
        subs,
        {"title": "FC Seoul", "body": "강원 vs 서울"},
        vapid_private_key="priv",
        webpush_fn=fake_webpush,
        max_workers=6,
    )
    assert sent == 4
    assert sorted(dead) == ["https://fcm.example/send/2", "https://fcm.example/send/4"]
    assert max_active >= 2
