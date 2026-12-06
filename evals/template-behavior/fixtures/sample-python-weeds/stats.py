def average(values: list[float]) -> float:
    return sum(values) / len(values)


def spread(values: list[float]) -> int:
    return max(values) - min(values)
