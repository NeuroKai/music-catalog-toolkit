"""Royalty split simulation with exact cent-level payouts.

>>> split_revenue(100_00, [("Artist", 70), ("Producer", 30)])
[('Artist', 7000), ('Producer', 3000)]
>>> sum(v for _, v in split_revenue(999, [("A", 33.33), ("B", 33.33), ("C", 33.34)]))
999
"""


def split_revenue(total_cents: int, participants: list) -> list:
    """Split total_cents by percentage, distributing remainder cents fairly.

    Percentages must sum to 100. Returns [(name, cents), ...] whose sum is
    exactly total_cents, so statements never drift by rounding.
    """
    pct_sum = sum(p for _, p in participants)
    if abs(pct_sum - 100) > 0.01:
        raise ValueError(f"Percentages must sum to 100, got {pct_sum}")
    raw = [(name, total_cents * pct / 100) for name, pct in participants]
    floors = [(name, int(value)) for name, value in raw]
    remainder = total_cents - sum(v for _, v in floors)
    order = sorted(range(len(raw)), key=lambda i: raw[i][1] - floors[i][1], reverse=True)
    result = [list(item) for item in floors]
    for i in order[:remainder]:
        result[i][1] += 1
    return [(name, cents) for name, cents in result]
