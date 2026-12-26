"""Printed figure widths (pure Python, no dependencies) shared by every figure script."""

# Inches. Venues within 2% of each other share a layout, too little to change the printed text size.
# For the exact width use \showthe\columnwidth or \showthe\textwidth (printed in pt; /72.27 -> in).
LAYOUTS = {
    "two-column": {"column": 3.281, "full": 6.875},
    "one-column": {"column": 5.5, "full": 5.5},
    "one-column-narrow": {"column": 4.803, "full": 4.803},  # Springer LNCS, 122 mm
}
VENUES = {
    **LAYOUTS,
    **dict.fromkeys(("cvpr", "iccv", "wacv", "icml", "aaai"), LAYOUTS["two-column"]),
    **dict.fromkeys(("neurips", "iclr"), LAYOUTS["one-column"]),
    "eccv": LAYOUTS["one-column-narrow"],
}


def venue_spec(venue: str) -> dict:
    key = venue.lower().replace(" ", "")
    if key not in VENUES:
        raise ValueError(f"unknown venue {venue!r}; choose from {sorted(VENUES)}")
    return VENUES[key]


def width(venue: str, span="column") -> float:
    """Printed width in inches. span: 'column' | 'full' | a fraction like 0.48 of full width."""
    spec = venue_spec(venue)
    if isinstance(span, (int, float)):
        return spec["full"] * float(span)
    if span not in ("column", "full"):
        raise ValueError("span must be 'column', 'full', or a float fraction of full width")
    return spec[span]
