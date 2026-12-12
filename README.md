# 2026.mekyle.com 🏔️

A Nordic-inspired portfolio rebuild. But this repo isn't just the finished site: it's the entire process of building it.

## 👋 Welcome to the Open Kitchen

You're looking at everything: the initial prompts, the specifications, the design decisions and the AI collaboration instructions. Not just polished code, but the messy reality of how software gets made.

Why expose all this?

Because after 25+ years of writing code, I've learnt something important: **knowing what to build matters as much as knowing how to build it**. The typing is the easy part. The thinking is where projects succeed or fail.

Most portfolios show you the finished meal. This one lets you watch the cooking.

## 🧠 What This Repo Demonstrates

**Spec-Driven Development** using [OpenSpec](./openspec/AGENTS.md): writing detailed specifications before touching code. This prevents the classic mistake of building the wrong thing really efficiently.

**AI-Assisted Development** with transparent prompting. The `CLAUDE.md` file contains every instruction given to AI tools. No magic, no hidden context: just clear direction.

**Iterative Design Thinking** through change proposals that capture *why* decisions were made, not just *what* was decided.

## 📂 What You'll Find

| File/Folder | Purpose |
|-------------|---------|
| `CLAUDE.md` | Project instructions for AI assistants |
| `INITIAL-PROMPT.md` | Comprehensive briefing on Zola, design and strategy |
| `openspec/` | Change proposals and capability specifications |
| `openspec/changes/` | Active work: proposals, designs and task breakdowns |
| `scripts/mail-dns.py` | Cloudflare DNS records that send `mekyle.com` mail to Proton Mail, with a dry run and a rollback |

## 🕰️ Previous Versions

Curious how my portfolio has evolved? Here are the archives:

| Year | Stack | Code | Live Site |
|------|-------|------|-----------|
| 2021 | Gridsome (Vue) | [GitHub](https://github.com/kylewelsby/2021.mekyle.com/) | [2021.mekyle.com](https://2021.mekyle.com) |
| 2018 | Jekyll | [GitHub](https://github.com/kylewelsby/2018.mekyle.com) | [2018.mekyle.com](https://2018.mekyle.com) |

## 🛠️ Tech Stack (2026)

- **Static Site Generator**: Zola (Rust-based, single binary)
- **Styling**: Sass with Nord colour palette
- **Hosting**: Cloudflare Pages
- **Target**: 100/100 Lighthouse across all categories

## 📬 Get in Touch

- GitHub: [@kylewelsby](https://github.com/kylewelsby)
- LinkedIn: [/in/mekyle](https://www.linkedin.com/in/mekyle/)
- Email: kyle.welsworth@pm.me
