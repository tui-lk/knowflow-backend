MAX_QUESTION_TOKENS = 2000



def estimate_tokens(text: str) -> int:
    """粗估 token 数：按字符数算，对中文贴近、对英文偏保守。

    宁可高估：截断时早一点砍，避免真超限。
    """
    return len(text)


def estimate_messages(messages: list[dict]) -> int:
    """messages 数组的总 token 估算，每条另加 4 的控制开销。"""
    return sum(estimate_tokens(m["content"]) + 4 for m in messages)

def trim_messages(messages, max_tokens=2000):
    """保留 system + 最近的消息；从最老丢，至少留一条。"""
    if not messages:
        return []

    system = messages[0]
    rest = messages[1:]

    kept = []
    total = estimate_tokens(system["content"]) + 4

    for m in reversed(rest):
        cost = estimate_tokens(m["content"]) + 4
        if total + cost > max_tokens and kept:
            break
        kept.append(m)
        total += cost

    kept.reverse()
    return [system] + kept