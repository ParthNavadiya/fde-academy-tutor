from .domain import Facts, Invoice

# Illustrative customer rule, not a statutory or financial threshold.
REVIEW_LIMIT_PAISE = 100_000


def check_invoice(invoice: Invoice) -> Facts:
    calculated = sum(line.quantity * line.unit_paise for line in invoice.lines)
    flags = []
    if calculated != invoice.declared_paise:
        flags.append("total_mismatch")
    if calculated >= REVIEW_LIMIT_PAISE:
        flags.append("large_total")
    return Facts(calculated_paise=calculated,
                 declared_paise=invoice.declared_paise, flags=flags)
