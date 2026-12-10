def format_claim_ref(number):
    if number < 1:
        raise ValueError("a claim number starts at 1")
    return f"CLM-{number:010d}"
