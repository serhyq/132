from toxic_bot.memory import ConversationMemory


def test_history_is_per_chat() -> None:
    mem = ConversationMemory(limit=5)
    mem.append(1, "user", "hi")
    mem.append(2, "user", "yo")
    assert [m.content for m in mem.history(1)] == ["hi"]
    assert [m.content for m in mem.history(2)] == ["yo"]


def test_history_window_evicts_oldest() -> None:
    mem = ConversationMemory(limit=3)
    for i in range(5):
        mem.append(1, "user", f"m{i}")
    assert [m.content for m in mem.history(1)] == ["m2", "m3", "m4"]


def test_clear_resets_chat() -> None:
    mem = ConversationMemory(limit=5)
    mem.append(1, "user", "hi")
    mem.clear(1)
    assert mem.history(1) == []


def test_zero_limit_disables_memory() -> None:
    mem = ConversationMemory(limit=0)
    mem.append(1, "user", "hi")
    assert mem.history(1) == []
