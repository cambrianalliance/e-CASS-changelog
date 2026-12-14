# e-CASS changelog

New features, improvements and announcements in e-CASS, in the same style as the concessions pages. Every push to `main` rebuilds and publishes the site.

## Add an update

Add a file to `entries/`, named `YYYY-MM-DD-short-name.md`:

```
---
title: Manage your over-tariff settings directly in e-CASS Web
date: 2026-12-14
type: feature
article: over-tariff-settings
---
The short overview people see when they open the dropdown.
```

- `type` is `feature`, `improvement` or `announcement`.
- `article` is optional. Leave it out when the overview says everything.

## Add a full article

Add `articles/<name>.md` with the same `title`, `date` and `type` lines, then the article in Markdown. Use `## Heading` for headings and `- ` for lists. Wrap a highlighted box in `:::callout` and `:::` lines. Point the entry at it with `article: <name>`.

## Files

- `assets/style.css`: the shared style kit (palette, type, badges, tabs, panels).
- `tools/build.py`: builds the site into `_site/`.
- Pages are marked `noindex` and `robots.txt` blocks search engines while we test.
