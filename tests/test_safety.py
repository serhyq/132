from toxic_bot.safety import RateLimiter


def test_allows_up_to_limit() -> None:
    limiter = RateLimiter(per_minute=3)
    assert limiter.allow(1)
    assert limiter.allow(1)
    assert limiter.allow(1)
    assert not limiter.allow(1)


def test_per_user_independent() -> None:
    limiter = RateLimiter(per_minute=1)
    assert limiter.allow(1)
    assert limiter.allow(2)
    assert not limiter.allow(1)
    assert not limiter.allow(2)


def test_zero_disables_limiter() -> None:
    limiter = RateLimiter(per_minute=0)
    for _ in range(100):
        assert limiter.allow(1)
