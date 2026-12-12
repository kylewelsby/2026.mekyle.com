#!/usr/bin/env python3
"""Moves mekyle.com mail from Cloudflare Email Routing to Proton Mail.

Usage: scripts/mail-dns.py status      read only: mail records, routing state, routing rules
       scripts/mail-dns.py verify      add the Proton verification TXT (mail flow does not change)
       scripts/mail-dns.py cutover     disable Email Routing, then set the Proton MX, SPF and DKIM
       scripts/mail-dns.py dmarc       set the DMARC policy to quarantine
       scripts/mail-dns.py rollback    remove the Proton MX and SPF, then enable Email Routing again

Add --dry-run to verify, cutover, dmarc or rollback to print the changes only.

The token comes from CLOUDFLARE_API_TOKEN, or from --token-file <path>.
It needs these permissions on the mekyle.com zone: DNS Edit, Zone Settings Edit,
Email Routing Rules Read.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ZONE = "mekyle.com"
API = "https://api.cloudflare.com/client/v4"

# Proton shows these two values in Settings > Domain names > mekyle.com > Review.
PROTON_VERIFICATION = "protonmail-verification=4ecedd9ca905575842c313732fc95b088933018f"
PROTON_DKIM_ID = "ddkegxjhm356q5k5pe5b2g52frykd3iilvwrp7ojdtoczxb5hkykq"

PROTON_MX = {"mail.protonmail.ch": 10, "mailsec.protonmail.ch": 20}
PROTON_SPF = "v=spf1 include:_spf.protonmail.ch ~all"
ROUTING_SPF = "v=spf1 include:_spf.mx.cloudflare.net ~all"
DKIM_SELECTORS = ("protonmail", "protonmail2", "protonmail3")

DRY_RUN = "--dry-run" in sys.argv


def token() -> str:
    if "--token-file" in sys.argv:
        return Path(sys.argv[sys.argv.index("--token-file") + 1]).read_text().strip()
    value = os.environ.get("CLOUDFLARE_API_TOKEN", "").strip()
    if not value:
        sys.exit("Set CLOUDFLARE_API_TOKEN or pass --token-file <path>.")
    return value


TOKEN = ""


def api(method: str, path: str, body: dict | None = None):
    request = urllib.request.Request(
        API + path,
        method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(request) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as error:
        sys.exit(f"{method} {path} failed with HTTP {error.code}: {error.read().decode()}")
    return payload["result"]


def change(method: str, path: str, body: dict | None, summary: str):
    print(("would " if DRY_RUN else "") + summary)
    if not DRY_RUN:
        api(method, path, body)


def unquote(content: str) -> str:
    return content.replace('" "', "").strip('"')


class Zone:
    def __init__(self):
        zones = api("GET", f"/zones?name={ZONE}")
        if not zones:
            sys.exit(f"The token cannot see the {ZONE} zone.")
        self.base = f"/zones/{zones[0]['id']}"

    def records(self, record_type: str, name: str) -> list[dict]:
        query = urllib.parse.urlencode({"type": record_type, "name": name, "per_page": 100})
        return api("GET", f"{self.base}/dns_records?{query}")

    def ensure(self, record_type: str, name: str, content: str, priority: int | None = None):
        wire = f'"{content}"' if record_type == "TXT" else content
        if any(unquote(record["content"]) == content for record in self.records(record_type, name)):
            print(f"ok    {record_type} {name} {content}")
            return
        body = {"type": record_type, "name": name, "content": wire, "ttl": 1}
        if record_type == "CNAME":
            body["proxied"] = False
        if priority is not None:
            body["priority"] = priority
        change("POST", f"{self.base}/dns_records", body, f"add   {record_type} {name} {content}")

    def delete(self, record: dict):
        change(
            "DELETE",
            f"{self.base}/dns_records/{record['id']}",
            None,
            f"del   {record['type']} {record['name']} {record['content']}",
        )

    def set_txt(self, name: str, prefix: str, content: str):
        """Replaces the one TXT record at `name` that starts with `prefix`, or adds it."""
        current = [r for r in self.records("TXT", name) if unquote(r["content"]).startswith(prefix)]
        if len(current) > 1:
            sys.exit(f"{name} has {len(current)} TXT records that start with {prefix}. Keep one.")
        if not current:
            self.ensure("TXT", name, content)
        elif unquote(current[0]["content"]) == content:
            print(f"ok    TXT {name} {content}")
        else:
            change(
                "PATCH",
                f"{self.base}/dns_records/{current[0]['id']}",
                {"content": f'"{content}"'},
                f"set   TXT {name} {content}",
            )

    def routing_enabled(self) -> bool:
        return bool(api("GET", f"{self.base}/email/routing")["enabled"])


def status(zone: Zone):
    for record_type, name in (
        ("MX", ZONE),
        ("TXT", ZONE),
        ("TXT", f"_dmarc.{ZONE}"),
        *(("CNAME", f"{selector}._domainkey.{ZONE}") for selector in DKIM_SELECTORS),
    ):
        for record in zone.records(record_type, name):
            content = unquote(record["content"])
            if record_type == "TXT" and name == ZONE and not content.startswith(("v=spf1", "protonmail-")):
                continue
            print(f"{record_type:5} {record['name']} {record.get('priority', '')} {content}")
    routing = api("GET", f"{zone.base}/email/routing")
    print(f"Email Routing: enabled={routing['enabled']} status={routing.get('status')}")
    for rule in api("GET", f"{zone.base}/email/routing/rules?per_page=50"):
        matchers = ", ".join(m.get("value", m["type"]) for m in rule["matchers"])
        actions = ", ".join(f"{a['type']} {' '.join(a.get('value', []))}" for a in rule["actions"])
        print(f"rule  enabled={rule['enabled']} {matchers} -> {actions}")


def verify(zone: Zone):
    if not PROTON_VERIFICATION:
        sys.exit("Set PROTON_VERIFICATION at the top of this script first.")
    zone.ensure("TXT", ZONE, PROTON_VERIFICATION)


def cutover(zone: Zone):
    if not PROTON_VERIFICATION or not PROTON_DKIM_ID:
        sys.exit("Set PROTON_VERIFICATION and PROTON_DKIM_ID at the top of this script first.")
    if not any(unquote(r["content"]) == PROTON_VERIFICATION for r in zone.records("TXT", ZONE)):
        sys.exit("The Proton verification TXT is missing. Run `verify` first.")
    if zone.routing_enabled():
        change("DELETE", f"{zone.base}/email/routing/dns", None, "disable Cloudflare Email Routing")
    for record in zone.records("MX", ZONE):
        if record["content"].rstrip(".") not in PROTON_MX:
            zone.delete(record)
    for host, priority in PROTON_MX.items():
        zone.ensure("MX", ZONE, host, priority)
    zone.set_txt(ZONE, "v=spf1", PROTON_SPF)
    for selector in DKIM_SELECTORS:
        target = f"{selector}.domainkey.{PROTON_DKIM_ID}.domains.proton.ch"
        zone.ensure("CNAME", f"{selector}._domainkey.{ZONE}", target)


def dmarc(zone: Zone):
    name = f"_dmarc.{ZONE}"
    current = [unquote(r["content"]) for r in zone.records("TXT", name)]
    tags = [tag.strip() for tag in current[0].split(";")] if current else []
    reports = [tag for tag in tags if tag.startswith(("rua=", "ruf="))]
    zone.set_txt(name, "v=DMARC1", "; ".join(["v=DMARC1", "p=quarantine", *reports]))


def rollback(zone: Zone):
    for record in zone.records("MX", ZONE):
        if record["content"].rstrip(".") in PROTON_MX:
            zone.delete(record)
    zone.set_txt(ZONE, "v=spf1", ROUTING_SPF)
    if not zone.routing_enabled():
        change("POST", f"{zone.base}/email/routing/dns", None, "enable Cloudflare Email Routing")


COMMANDS = {"status": status, "verify": verify, "cutover": cutover, "dmarc": dmarc, "rollback": rollback}

if __name__ == "__main__":
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command not in COMMANDS:
        sys.exit(__doc__)
    TOKEN = token()
    COMMANDS[command](Zone())
