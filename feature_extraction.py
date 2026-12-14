
import re
import ipaddress
from urllib.parse import urlparse, unquote

import gzip
from functools import lru_cache
from itertools import takewhile
from pathlib import Path


FEATURE_COLUMNS = [
    "URLLength",
    "DomainLength",
    "IsDomainIP",
    "TLDLength",
    "NoOfSubDomain",
    "IsHTTPS",
    "NoOfLettersInURL",
    "NoOfDegitsInURL",
    "LetterRatioInURL",
    "DegitRatioInURL",
    "NoOfEqualsInURL",
    "NoOfQMarkInURL",
    "NoOfAmpersandInURL",
    "NoOfOtherSpecialCharsInURL",
    "SpacialCharRatioInURL",
    "HasObfuscation",
    "NoOfObfuscatedChar",
    "ObfuscationRatio",
    "HasAtSymbol",
    "HasHyphen",
    "HasPort",
    "HasFragment",
    "SuspiciousWordCount",
    "HasPunycode",
    "HasEncodedChar"
]


SUSPICIOUS_WORDS = [
    "login", "verify", "verification", "account",
    "secure", "update", "password", "signin",
    "banking", "confirm", "wallet", "payment",
    "free", "bonus", "suspended"
]


@lru_cache(maxsize=1)
def suffix_rules():
    path = Path(__file__).parent / "assets" / "public_suffix_list.dat.gz"

    with gzip.open(path, "rt", encoding="utf-8") as source:
        return {
            rule.encode("idna").decode("ascii").lower()
            for line in takewhile(
                lambda line: "===END ICANN DOMAINS===" not in line,
                source
            )
            if (rule := line.strip()) and not rule.startswith("//")
        }


def domain_parts(host):
    try:
        ip = ipaddress.ip_address(host)
        return str(ip), 0, 0, True

    except ValueError:
        pass

    try:
        host = host.encode("idna").decode("ascii").lower()

    except UnicodeError as error:
        raise ValueError("Nama domain tidak valid.") from error

    labels = host.split(".")
    valid_label = r"[a-z0-9]\(?:[a-z0-9-]{0,61}[a-z0-9])?"

    if (
        len(host) > 253
        or len(labels) < 2
        or labels[-1].isdigit()
        or any(
            not re.fullmatch(valid_label, label)
            for label in labels
        )
    ):
        raise ValueError(
            "Masukkan nama domain lengkap atau alamat IP yang valid."
        )

    rules = suffix_rules()
    size = 1

    for index in range(len(labels)):
        tail = ".".join(labels[index:])

        if "!" + tail in rules:
            size = len(labels) - index - 1
            break

        if tail in rules:
            size = max(size, len(labels) - index)

        if index and "*." + tail in rules:
            size = max(size, len(labels) - index + 1)

    if len(labels) <= size:
        return host, 0, len(labels[-1]), False

    return (
        ".".join(labels[-size-1:]),
        len(labels) - size - 1,
        len(labels[-1]),
        False
    )


def normalize_url(url):
    url = str(url).strip()

    if (
        not url
        or any(c.isspace() or ord(c) < 32 for c in url)
        or chr(92) in url
    ):
        raise ValueError("Masukkan satu URL tanpa spasi.")

    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "http://" + url

    try:
        parsed = urlparse(url)
        host = parsed.hostname
        port = parsed.port

    except ValueError as error:
        raise ValueError("Hostname atau port tidak valid.") from error

    if parsed.scheme not in {"http", "https"} or not host:
        raise ValueError(
            "Gunakan URL web HTTP atau HTTPS dengan hostname lengkap."
        )

    authority = parsed.netloc.rsplit("@", 1)[-1]

    if (
        authority.endswith(":")
        or port == 0
        or (
            authority.startswith("[")
            and not re.fullmatch(
                r"\[[^\]]+\](?::[0-9]+)?",
                authority
            )
        )
    ):
        raise ValueError("Hostname atau port tidak valid.")

    return url, parsed


def analyze_url(url):
    url, parsed = normalize_url(url)

    hostname = parsed.hostname.lower().removesuffix(".")

    group, subdomain_count, tld_length, is_domain_ip = domain_parts(
        hostname
    )

    letters = len(re.findall(r"[a-zA-Z]", url))
    digits = len(re.findall(r"[0-9]", url))

    url_length = len(url)

    equals_count = url.count("=")
    question_count = url.count("?")
    ampersand_count = url.count("&")

    special_chars = len(re.findall(r"[^a-zA-Z0-9]", url))

    decoded_url = unquote(url)
    obfuscated_count = len(re.findall(r"%[0-9a-fA-F]{2}", url))

    suspicious_count = sum(
        1 for word in SUSPICIOUS_WORDS
        if word in url.lower()
    )

    features = {
        "URLLength": url_length,
        "DomainLength": len(hostname),
        "IsDomainIP": int(is_domain_ip),
        "TLDLength": tld_length,
        "NoOfSubDomain": subdomain_count,
        "IsHTTPS": 1 if parsed.scheme.lower() == "https" else 0,
        "NoOfLettersInURL": letters,
        "NoOfDegitsInURL": digits,
        "LetterRatioInURL": letters / url_length if url_length else 0,
        "DegitRatioInURL": digits / url_length if url_length else 0,
        "NoOfEqualsInURL": equals_count,
        "NoOfQMarkInURL": question_count,
        "NoOfAmpersandInURL": ampersand_count,
        "NoOfOtherSpecialCharsInURL": special_chars,
        "SpacialCharRatioInURL": special_chars / url_length if url_length else 0,
        "HasObfuscation": 1 if obfuscated_count > 0 else 0,
        "NoOfObfuscatedChar": obfuscated_count,
        "ObfuscationRatio": obfuscated_count / url_length if url_length else 0,
        "HasAtSymbol": 1 if "@" in url else 0,
        "HasHyphen": 1 if "-" in hostname else 0,
        "HasPort": int(parsed.port is not None),
        "HasFragment": 1 if bool(parsed.fragment) else 0,
        "SuspiciousWordCount": suspicious_count,
        "HasPunycode": 1 if "xn--" in hostname else 0,
        "HasEncodedChar": 1 if decoded_url != url else 0
    }

    return features, hostname, group
