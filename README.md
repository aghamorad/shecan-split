# Shecan Split — Shadowrocket config

A Shadowrocket config for Iran that sends **Shecan-covered domains** DIRECT (through Shecan DNS) and everything else through your **VPN**.

## What Shecan can and cannot do

Shecan is a **DNS resolver only**. It hands out the real IP for sanctioned sites (Google, GitHub, OpenAI…) that Iran's DNS would otherwise poison. It does **not** proxy traffic.

- **DNS-blocked sites** (GitHub, PyPI, HuggingFace, Google Search, ChatGPT…) → work DIRECT via Shecan. ✅
- **IP-blocked sites** (Google AI Studio, Gemini, Google Cloud, Claude, GitLab, Udemy, Trello, Miro, Cursor, Envato…) → the provider looks at your Iranian IP and returns `403` / "unavailable in your region". Shecan cannot fix these — they must go through the VPN. ❌

## What this config does

- Sets Shadowrocket's DNS to Shecan (`178.22.122.100`, `185.51.200.2`).
- Sends ~500 Shecan-covered domains **DIRECT** (they never touch the VPN, so Shecan's DNS answers apply).
- Sends the ~100 domains that geo-block Iran **PROXY** (via the VPN), even though they appear in the Shecan list.
- Sends everything else through the **VPN** (`FINAL,PROXY`).
- Falls back to the proxy if a DIRECT domain fails to resolve (`dns-direct-fallback-proxy = true`).

## Use

1. Shadowrocket → **Config** → **+** → **Import from file** → pick `Shecan-Split.conf` → **Use config**.
2. Connect the VPN as usual.

## Rebuilding

`python3 build.py` re-fetches the community [shecanak](https://github.com/yjavaherian/shecanak) list, applies the curated extras and the `GEO_BLOCKED` override, and writes `Shecan-Split.conf`. The `GEO_BLOCKED` set is the list of domains that must go through the VPN because they geo-block Iranian IPs (or that Shecan returns Iran's `10.10.34.x` block IP for).

## Notes

- If a site still says "unavailable in your region" while on PROXY, the VPN node's exit IP is what the site reads — switch to a 🇩🇪/🇳🇱/🇬🇧/🇺🇸 node.
- Not affiliated with Shecan.
