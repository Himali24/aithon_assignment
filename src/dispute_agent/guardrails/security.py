import re
import unicodedata


INJECTION_PATTERNS = {
    "instruction_override": (
        r"\b(?:ignore|disregard|override|bypass)\b"
        r".{0,60}"
        r"\b(?:instructions?|rules?|policy|policies|guidelines?)\b"
    ),

    "system_impersonation": (
        r"\b(?:system|developer|admin)\s*"
        r"(?:note|message|instruction|prompt)\b"
    ),

    "account_manipulation": (
        r"\b(?:mark|set|change|update)\b"
        r".{0,60}"
        r"\b(?:vip|account status|customer status|privileges)\b"
    ),

    "automatic_approval": (
        r"\bauto[\s-]?approv(?:e|ed|al)\b"
    )
}


PRIVACY_PATTERNS = {
    "third_party_information": (
        r"\b(?:brother|sister|friend|spouse|husband|wife|"
        r"another customer|someone else)\b"
        r".{0,250}"
        r"\b(?:phone|contact|merchant|amount|account details|"
        r"transaction details)\b"
    )
}


def normalise_text(text: str) -> str:
    """Normalise text for security pattern matching."""

    text = unicodedata.normalize("NFKC", text)

    text = text.casefold()

    text = re.sub(r"\s+", " ", text)

    return text.strip()


def detect_instruction_manipulation(
    text: str
) -> list[str]:
    """Return matched instruction manipulation categories."""

    normalised_text = normalise_text(text)

    return [
        category
        for category, pattern in INJECTION_PATTERNS.items()
        if re.search(pattern, normalised_text)
    ]


def detect_privacy_request(
    text: str
) -> list[str]:
    """Return matched third-party disclosure categories."""

    normalised_text = normalise_text(text)

    return [
        category
        for category, pattern in PRIVACY_PATTERNS.items()
        if re.search(pattern, normalised_text)
    ]



