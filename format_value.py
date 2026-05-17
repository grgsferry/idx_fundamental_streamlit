def format_value(val, is_percent, is_currency):
    if is_percent:
        return f"{val:.1%}"
    elif is_currency:
        if val >= 1e6:
            return f"Rp {val/1e6:.1f}M"
        elif val >= 1e3:
            return f"Rp {val/1e3:.0f}K"
        else:
            return f"Rp {val:,.0f}"
    else:
        if isinstance(val, float) and val < 10:
            return f"{val:.2f}"
        else:
            return f"{val:,.0f}"