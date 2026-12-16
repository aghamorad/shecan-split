#!/usr/bin/env python3
"""Rebuild Shecan-Split.conf from the community Shecan domain list + curated extras."""

import csv
import io
import re
import urllib.request

SRC = "https://raw.githubusercontent.com/yjavaherian/shecanak/main/domains.csv"

EXTRA = """
chatgpt.com openai.com oaistatic.com oaiusercontent.com auth0.openai.com
gemini.google.com aistudio.google.com generativelanguage.googleapis.com ai.google.dev
claude.ai anthropic.com cursor.com cursor.sh cursor.ai
notebooklm.google.com notebook.google.com perplexity.ai flow.google.com
epicgames.com riotgames.com valorant.com steampowered.com steamcommunity.com steamstatic.com
battle.net blizzard.com battlenet.com
github.com githubusercontent.com githubassets.com github.io githubapp.com
docker.com docker.io dockerhub.com
colab.research.google.com cloudflare.com cloudflarepages.com pages.cloudflare.com
adobe.com adobelogin.com unity.com unity3d.com
""".split()


GEO_BLOCKED = set()
for _line in """
# Google Cloud / Google frontend geo-blocks Iranian IPs ("403 - your client does not
# have permission to get URL / from this server"), so these must go through the VPN.
ai.google ai.google.dev aistudio.google.com api.daily.dev business.google.com
classroom.google.com cloud.google.com codecov.io conan.io design.google.com
developer.chrome.com developers.google.com firebase.google.com flow.google.com
fuchsia.dev gcr.io gemini.google.com generativelanguage.googleapis.com gitpod.io
godoc.org golang.org grow.google hex.pm ipinfo.io issuetracker.google.com k8s.io
libraries.io linuxquestions.org lit.dev notebook.google.com notebooklm.google.com
one.google.com openreview.net overleaf.com payments.google.com pub.dev
registry.k8s.io schema.org sentry.io serverpilot.io siteground.com
tagmanager.google.com toggl.com victoriametrics.com wandb.ai web.dev
# Other services that refuse Iranian IPs (403 / 451 / "unavailable in your region")
claude.ai cursor.com cursor.sh miro.com invis.io invisionapp.com segment.com
registry.terraform.io coursehero.com gitlab.com moz.com udemy.com upwork.com
trello.com godbolt.org grabcad.com bestbuy.com mailchimp.com unity3d.com
origin.com microchip.com google.qualtrics.com convertio.me coreldraw.com
nvcr.io swaggerhub.com teamviewer.com 3docean.net audiojungle.net codecanyon.net
envato.com graphicriver.net photodune.net themeforest.net videohive.net
hetzner.company launchpad.net redis.io altn.com leech.com
# Shecan itself returns Iran's block IP (10.10.34.x) for these
adservice.google.com bit.ly coinbase.com curd.io dns.google dns.google.com
igdb.com is.gd justpaste.it metasploit.com openvpn.net sites.google.com
softonic.com terrytao.wordpress.com tinyurl.com unsplash.com wtfismyip.com
""".splitlines():
    _line = _line.strip()
    if _line and not _line.startswith("#"):
        GEO_BLOCKED.update(_line.split())

def load_domains():
    raw = urllib.request.urlopen(SRC, timeout=30).read().decode("utf-8", "ignore")
    doms = set()
    for row in csv.reader(io.StringIO(raw)):
        if not row:
            continue
        d = row[0].strip().rstrip(".").lower()
        if d and re.match(r"^[a-z0-9][a-z0-9.-]*\.[a-z]{2,}$", d):
            doms.add(d)
    doms.update(EXTRA)
    for bad in ("google.com", "googleapis.com", "googleusercontent.com", "gstatic.com", "youtube.com"):
        doms.discard(bad)
    return sorted(doms)


GENERAL = """[General]
bypass-system = true
skip-proxy = 192.168.0.0/16, 10.0.0.0/8, 172.16.0.0/12, localhost, *.local, captive.apple.com
tun-excluded-routes = 10.0.0.0/8, 127.0.0.0/8, 169.254.0.0/16, 172.16.0.0/12, 192.168.0.0/16, 224.0.0.0/4, 255.255.255.255/32
dns-server = 178.22.122.100, 185.51.200.2
fallback-dns-server = system
ipv6 = false
prefer-ipv6 = false
dns-direct-system = false
dns-direct-fallback-proxy = true
private-ip-answer = true
udp-policy-not-supported-behaviour = REJECT
use-local-host-item-for-proxy = false
icmp-auto-reply = true
always-reject-url-rewrite = false
"""


def build():
    doms = sorted(set(load_domains()) - GEO_BLOCKED)
    lines = [
        "# Shecan Split — Shadowrocket config",
        "# Shecan-covered (sanctioned) domains: DIRECT via Shecan DNS (178.22.122.100 / 185.51.200.2)",
        "# Everything else: PROXY (the VPN).",
        "",
        GENERAL,
        "[Rule]",
        "# --- Shecan-handled domains: bypass the VPN ---",
    ]
    lines += [f"DOMAIN-SUFFIX,{d},DIRECT" for d in doms]
    lines += ["", "# --- geo-blocked by the service (Iran IP) → must use the VPN ---"]
    lines += [f"DOMAIN-SUFFIX,{d},PROXY" for d in sorted(GEO_BLOCKED)]
    lines += [
        "",
        "# --- local/private ---",
        "IP-CIDR,127.0.0.0/8,DIRECT,no-resolve",
        "IP-CIDR,10.0.0.0/8,DIRECT,no-resolve",
        "IP-CIDR,172.16.0.0/12,DIRECT,no-resolve",
        "IP-CIDR,192.168.0.0/16,DIRECT,no-resolve",
        "",
        "# --- everything else through the VPN ---",
        "FINAL,PROXY",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    out = build()
    open("Shecan-Split.conf", "w").write(out)
    print(f"wrote Shecan-Split.conf ({len(out)} bytes)")
