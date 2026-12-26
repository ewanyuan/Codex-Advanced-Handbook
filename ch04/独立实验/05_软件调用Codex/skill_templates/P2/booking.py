"""Reservation intervals are expressed as integer minutes from midnight."""
def conflicts(existing_start,existing_end,new_start,new_end):
    if not 0 <= existing_start < existing_end <= 1440 or not 0 <= new_start < new_end <= 1440:
        raise ValueError("invalid interval")
    # Known defect: two overlapping intervals with different start times are missed.
    return existing_start == new_start
