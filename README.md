# 🎁 GitHub Wrapped 2026

**Your year on GitHub, wrapped** — a colourful, single-page recap in the spirit of
Spotify Wrapped and YouTube Recap: bold colour blocks, oversized numbers, an animated
year curve, and your busiest day in lights. Open source, one HTML file, no build step.

This repo is [@IamAmasai](https://github.com/IamAmasai)'s own 2026 Wrapped —
**2,120 contributions · 1,902 commits · 220 pull requests · 98% merge rate · a 732-contribution November** —
and it's built to be forked: swap in your numbers and ship your own.

> ⭐ **If this made you smile, [star the repo](https://github.com/IamAmasai/github-wrapped-2026) and [follow @IamAmasai](https://github.com/IamAmasai)** — more open tools from Ansai Technologies are coming.

## 📸 Screenshots

<!-- TODO: drop screenshots in docs/ and link them here -->
| Hero | The year curve | The surge |
| --- | --- | --- |
| _screenshot placeholder_ | _screenshot placeholder_ | _screenshot placeholder_ |

## 🚀 Make your own

1. **Get your numbers** (one command, stdlib-only Python — nothing to install):

   ```bash
   # Recommended: full, accurate stats (same source as GitHub's profile graph)
   GITHUB_TOKEN=ghp_yourtoken python3 fetch_stats.py YOUR-USERNAME

   # Or token-free (REST fallback — totals will undercount, see below)
   python3 fetch_stats.py YOUR-USERNAME
   ```

   The script prints a JSON object. A token is any GitHub personal access token —
   no special scopes are needed for public data; it is only required because the
   GraphQL API doesn't answer anonymous calls.

2. **Paste the JSON** into `index.html`, replacing the `const WRAPPED = {...}` block
   at the top of the `<script>` (it's clearly marked with a ★).

3. **Open or deploy.** Double-click `index.html`, or drop it on GitHub Pages,
   Netlify, Vercel — anywhere static. Done. 🎉

Optionally edit the hero line, the project cards and the closing copy in `index.html`
to tell your own story.

## 🔢 Where the numbers come from

Accuracy matters — a Wrapped with wrong numbers is just fan fiction. Two sources:

| Numbers | Source |
| --- | --- |
| Total contributions (2,120), monthly contributions curve, busiest day, commit counts (1,902), growth vs 2025 | **GitHub GraphQL API** — `contributionsCollection` + `contributionCalendar`. The same source as the contribution graph on your profile (and the one GitHub Unwrapped uses). Needs `GITHUB_TOKEN`. |
| Pull requests opened (220) | GraphQL `totalPullRequestContributions` |
| Pull requests merged (215), merge rate, public repo count (40), languages | **GitHub REST API** — search + users endpoints |

⚠️ **Why the token matters:** without one, `fetch_stats.py` falls back to the REST
*commit search* endpoint, which only sees commits reachable from default branches and
misses other contribution types — it reported 1,939 commits for this repo's author where
the contributions calendar shows 2,120 total contributions. The fallback is a floor,
not the headline. Use a token for the real numbers.

## 🛠️ What's inside

- `index.html` — the whole experience: one self-contained page (inline CSS/JS,
  Google Fonts the only external asset). Scroll-reveal cards, count-up numbers,
  an animated monthly bar chart, a merge-rate ring, a marquee, and a star/follow CTA.
  All stats live in the single `WRAPPED` config object.
- `fetch_stats.py` — the stats fetcher described above.
- `LICENSE` — MIT.

## 📄 Licence

MIT — see [LICENSE](LICENSE). Copyright © 2026 Melchizedek Amasai / Ansai Technologies.
Fork it, remix it, wrap your own year.

---

Built by [Melchizedek Amasai](https://github.com/IamAmasai) — Founder & Lead Engineer,
[Ansai Technologies](https://ansaitechnologies.co.ke), Nairobi. GitHub Campus Expert.
⭐ [Star this repo](https://github.com/IamAmasai/github-wrapped-2026) · 🐙 [Follow @IamAmasai](https://github.com/IamAmasai)
