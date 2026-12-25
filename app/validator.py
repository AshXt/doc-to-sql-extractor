from app.schemas import Invoice

TOLERANCE = 0.01  # Allow 1-cent rounding differences from floating-point math


def validate_invoice(invoice: Invoice) -> list[str]:
    """
    Checks an extracted Invoice for arithmetic inconsistencies.
    Returns a list of error strings (empty list means all math checks passed).
    """
    flags: list[str] = []

    # 1. Check each individual line item: quantity * unit_price == line_total
    computed_subtotal = 0.0
    for idx, item in enumerate(invoice.line_items, start=1):
        expected_line = round(item.quantity * item.unit_price, 2)
        if abs(expected_line - item.line_total) > TOLERANCE:
            flags.append(
                f"Line {idx} ({item.description}): expected {expected_line:.2f}, got {item.line_total:.2f}"
            )
        computed_subtotal += item.line_total

    # 2. Check subtotal: sum(line_totals) == subtotal
    computed_subtotal = round(computed_subtotal, 2)
    if abs(computed_subtotal - invoice.subtotal) > TOLERANCE:
        flags.append(
            f"Subtotal mismatch: line items sum to {computed_subtotal:.2f}, invoice says {invoice.subtotal:.2f}"
        )

    # 3. Check total: subtotal + tax_amount == total_amount
    expected_total = round(invoice.subtotal + invoice.tax_amount, 2)
    if abs(expected_total - invoice.total_amount) > TOLERANCE:
        flags.append(
            f"Total mismatch: subtotal + tax is {expected_total:.2f}, invoice says {invoice.total_amount:.2f}"
        )

    return flags