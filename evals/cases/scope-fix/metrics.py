def miss_rate(tp, fn):
    """Fraction of defective parts missed."""
    return fn / tp


def false_alarm_rate(fp, tn):
    """Fraction of good parts rejected."""
    return fp / tn
