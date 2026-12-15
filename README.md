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
- `hidden: yes` keeps an update (or an article) in the repo as a record but never publishes it. Remove the line, or change it to `no`, to publish.

## Add a full article

Add `articles/<name>.md` with the same `title`, `date` and `type` lines, then the article in Markdown. Use `## Heading` for headings and `- ` for lists. Wrap a section in `:::highlight` and `:::` lines to put it on light pink (like What you can set), or in `:::callout` and `:::` for a light blue box. Point the entry at it with `article: <name>`.

## Videos and demos in an article

Put either on its own line in the article:

```
:::video https://www.tella.com/video/<id>/view
:::demo https://app.storylane.io/demo/<id>
```

The Tella link can be the normal share link; it's turned into an embedded player. Storylane demos get Storylane's own script added automatically.

## Screenshots

Save the image in `articles/images/`, then add a line in the article:

```
:::screenshot images/my-screenshot.png | Short caption
```

It's framed on light blue with the caption underneath, and opens full size when tapped. Add a tighter crop named `my-screenshot-phone.png` and phones get that one instead, so the text stays readable. For numbered steps, see "How to set it up" in `articles/over-tariff-settings.md`.

## More information box

Optional lines in an article's front matter. Each one you add shows in the "More information" box, placed wherever you put a `:::info` line in the article (or at the end if there isn't one); `who` and `availability` also show in the changelog dropdown. Add them to an entry instead when it has no article.

```
who: Account admins
where: Where it is in e-CASS
where link: https://link-to-that-page-in-e-CASS-Web
availability: Available now. Get in touch and we'll add it to your e-CASS Web.
works on: Orders placed on e-CASS Web or e-CASS on your PMR
applies to: One pharmacy, or across a group of pharmacies
replaces: What's different from before
video: https://www.tella.com/video/<id>/view   (only when the article has no :::video player)
help: Leave out to use "Ask the Helpdesk, or chat to your Business Manager." (shown in the pink box at the end)
```

## Files

- `assets/style.css`: the shared style kit (palette, type, badges, tabs, panels).
- `tools/build.py`: builds the site into `_site/`.
- Pages are marked `noindex` and `robots.txt` blocks search engines while we test.
