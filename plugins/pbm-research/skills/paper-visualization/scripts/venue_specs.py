"""Venue page geometry (pure Python, no dependencies) shared by figstyle and check_figure."""

# --------------------------------------------------------------------------------------
# Venue geometry (inches). Verify against your actual template with
#   \showthe\columnwidth  /  \showthe\textwidth   (values are printed in pt; /72.27 -> in)
# --------------------------------------------------------------------------------------
VENUES = {
    # two-column, Times 10pt
    "cvpr":    {"column": 3.281, "full": 6.875, "columns": 2, "body_pt": 10},
    "iccv":    {"column": 3.281, "full": 6.875, "columns": 2, "body_pt": 10},
    "wacv":    {"column": 3.281, "full": 6.875, "columns": 2, "body_pt": 10},
    "icml":    {"column": 3.25,  "full": 6.75,  "columns": 2, "body_pt": 10},
    # single-column
    "neurips": {"column": 5.5,   "full": 5.5,   "columns": 1, "body_pt": 10},
    "iclr":    {"column": 5.5,   "full": 5.5,   "columns": 1, "body_pt": 10},
    "eccv":    {"column": 4.803, "full": 4.803, "columns": 1, "body_pt": 10},  # LNCS 122 mm
    "aaai":    {"column": 3.3,   "full": 7.0,   "columns": 2, "body_pt": 10},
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
