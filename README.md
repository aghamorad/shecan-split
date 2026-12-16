# Shecan Split — Shadowrocket config

A Shadowrocket config for Iran that lets **Shecan DNS** handle *sanctioned* sites (Google/Antigravity, ChatGPT, GitHub, Steam…) while your **VPN** handles *filtered* sites (Instagram, X, YouTube…).

## The problem

Two different walls:

- **Filtered** — blocked from Iran's side (Instagram, X, YouTube…). A VPN fixes this.
- **Sanctioned** — blocked from the provider's side (Google, OpenAI, GitHub…). A VPN fixes this too, *except* when the VPN's exit IP is still geolocated to Iran, which is common for Iranian VPN nodes.

Shecan DNS clears the sanctioned wall by handing out its own proxy IPs — but only to queries coming from an Iranian IP. Turn on a VPN and Shadowrocket takes DNS over, so Shecan never gets asked.

## What this config does

- Sets Shadowrocket's DNS to Shecan (`178.22.122.100`, `185.51.200.2`).
- Sends ~600 Shecan-covered domains **DIRECT** (they never touch the VPN, so Shecan's DNS answers apply).
- Sends everything else through the **VPN** (`FINAL,PROXY`).
- Falls back to the proxy if a DIRECT domain fails to resolve (`dns-direct-fallback-proxy = true`) — no leaks.

## Use

1. Shadowrocket → **Config** → **+** → **Import from file** → pick `Shecan-Split.conf` → **Use config**.
2. Connect the VPN as usual.

## Notes

- The domain list is Shecan's own site categories (AI, games, dev tools) plus the community [shecanak](https://github.com/yjavaherian/shecanak) list.
- If Antigravity still says "location isn't supported", the node's exit IP is what Google reads — switch to a 🇩🇪/🇳🇱/🇬🇧/🇺🇸 node.
- Not affiliated with Shecan.
