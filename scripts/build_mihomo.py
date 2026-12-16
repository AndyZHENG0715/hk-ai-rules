"""Generate classical Mihomo YAML providers from the same inputs as sing-box."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "hk-ai-whitelist": "hk-ai-whitelist",
    "ai-supplement": "supplement",
    "hk-ai-upstream": "hk-ai-upstream",
}
KINDS = {"domain": "DOMAIN", "domain_suffix": "DOMAIN-SUFFIX", "domain_regex": "DOMAIN-REGEX"}


def convert(data):
    # Only domain matchers share the same OR semantics within these source rules.
    entries = set()
    for rule in data["rules"]:
        for key, values in rule.items():
            if key not in KINDS:
                raise ValueError(f"Unsupported matcher: {key}")
            if isinstance(values, str):
                values = [values]
            for value in values:
                if not value or any(c in value for c in ",\r\n"):
                    raise ValueError(f"Invalid classical rule value: {value!r}")
                if key == "domain_suffix" and value.startswith("."):
                    raise ValueError(f"Subdomain-only suffix requires explicit conversion: {value}")
                entries.add(f"{KINDS[key]},{value}")
    if not entries:
        raise ValueError("Empty rule provider")
    return sorted(entries)


def main():
    out = ROOT / "mihomo"
    out.mkdir(exist_ok=True)
    for target, source in SOURCES.items():
        rules = convert(json.loads((ROOT / f"{source}.json").read_text(encoding="utf-8")))
        payload = "".join(f"  - {json.dumps(rule, ensure_ascii=False)}\n" for rule in rules)
        (out / f"{target}.yaml").write_text("payload:\n" + payload, encoding="utf-8")
        print(f"{target}: {len(rules)}")


if __name__ == "__main__":
    main()
