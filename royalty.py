"""Royalty split simulation with exact cent-level payouts.

>>> split_revenue(100_00, [("Artist", 70), ("Producer", 30)])
[('Artist', 7000), ('Producer', 3000)]
>>> sum(v for _, v in split_revenue(999, [("A", 33.33), ("B", 33.33), ("C", 33.34)]))
999
"""


from decimal import Decimal, InvalidOperation
from fractions import Fraction


def split_revenue(total_cents: int, participants: list) -> list:
    """Split total_cents by percentage, distributing remainder cents fairly.

    Percentages must sum to 100. Returns [(name, cents), ...] whose sum is
    exactly total_cents, so statements never drift by rounding.
    """
    if type(total_cents) is not int or total_cents < 0:
        raise ValueError("total_cents must be a nonnegative integer")
    if not participants:
        raise ValueError("At least one participant is required")
    weights = []
    names = set()
    for name, pct in participants:
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError("Participant names must be nonempty and unique")
        names.add(name)
        try:
            value = Decimal(str(pct))
        except (InvalidOperation, ValueError) as exc:
            raise ValueError("Invalid percentage") from exc
        if not value.is_finite() or not 0 <= value <= 100:
            raise ValueError("Each percentage must be finite and between 0 and 100")
        weights.append((name, Fraction(value)))
    pct_sum = sum(p for _, p in weights)
    if pct_sum != 100:
        raise ValueError(f"Percentages must sum to 100, got {pct_sum}")
    raw = [(name, total_cents * pct / 100) for name, pct in weights]
    floors = [(name, int(value)) for name, value in raw]
    remainder = total_cents - sum(v for _, v in floors)
    order = sorted(range(len(raw)), key=lambda i: raw[i][1] - floors[i][1], reverse=True)
    result = [list(item) for item in floors]
    for i in order[:remainder]:
        result[i][1] += 1
    return [(name, cents) for name, cents in result]
