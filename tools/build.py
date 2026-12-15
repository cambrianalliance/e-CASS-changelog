"""Build the e-CASS changelog site into _site/.

entries/*.md   one file per update (front matter + short overview shown in the dropdown)
articles/*.md  full-length articles, linked from an entry with `article: <file name without .md>`
"""
import datetime, html, os, re, shutil, sys
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '_site')
TYPES = {  # value in front matter: (badge label, tab label)
    'feature': ('New feature', 'New features'),
    'improvement': ('Improvement', 'Improvements'),
    'announcement': ('Announcement', 'Announcements'),
}
# Optional "Good to know" facts, in display order: front matter key -> label
FACTS = [
    ('who', 'Who can use it'),
    ('where', 'Where to find it'),
    ('availability', 'Availability & setup'),
    ('works on', 'Works on'),
    ('applies to', 'Applies to'),
    ('replaces', 'What changes'),
    ('video', 'Video tip'),
]
DEFAULT_HELP = 'Ask the Helpdesk, or chat to your Business Manager.'
SHORT_FACTS = ('who', 'availability')  # shown in the changelog dropdown
MONTHS = 'January February March April May June July August September October November December'.split()
CHEV_DOWN = '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'
ARROW = '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
BACK = '<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M15 6l-6 6 6 6"/></svg>'
e = html.escape
# Changes whenever style.css changes, so browsers fetch the new styles straight away
import hashlib
CSS_VERSION = hashlib.sha1(open(os.path.join(ROOT, 'assets', 'style.css'), 'rb').read()).hexdigest()[:8]


def read(path):
    text = open(path, encoding='utf-8').read()
    m = re.match(r'---\n(.*?)\n---\n(.*)', text, re.S)
    if not m:
        sys.exit(f'{path}: missing the --- front matter block at the top')
    meta = {}
    for line in m.group(1).splitlines():
        if ':' in line:
            k, v = line.split(':', 1)
            meta[k.strip()] = v.strip()
    for k in ('title', 'date', 'type'):
        if not meta.get(k):
            sys.exit(f'{path}: front matter needs "{k}:"')
    if meta['type'] not in TYPES:
        sys.exit(f'{path}: type must be one of {", ".join(TYPES)}')
    meta['date'] = datetime.date.fromisoformat(meta['date'])
    meta['slug'] = os.path.splitext(os.path.basename(path))[0]
    return meta, m.group(2).strip()


TELLA_OPTIONS = 'b=0&title=0&a=1&loop=0&t=0&muted=0&wt=1&o=1'  # from Tella's embed code


def tella_embed(url):
    m = re.search(r'tella\.(?:tv|com)/video/([^/?#]+)(?:/\w+)?(\?[^#\s]*)?', url)
    if not m:
        return url
    return f'https://www.tella.com/video/{m.group(1)}/embed' + (m.group(2) or '?' + TELLA_OPTIONS)


def phone_source(src):
    """If articles/<name>-phone.png exists, phones get that tighter crop instead."""
    base, ext = os.path.splitext(src)
    if os.path.exists(os.path.join(ROOT, 'articles', base + '-phone' + ext)):
        return f'<source media="(max-width:640px)" srcset="{e(base)}-phone{ext}">'
    return ''


def embeds(text):
    """':::video <Tella link>' and ':::demo <Storylane link>' lines become embedded players."""
    def video(m):
        return (f'<figure class="embed video"><iframe src="{e(tella_embed(m.group(1)))}" title="Video tip" loading="lazy" '
                f'allow="autoplay; fullscreen" allowfullscreen allowtransparency></iframe></figure>')

    def demo(m):
        src = m.group(1) + ('&' if '?' in m.group(1) else '?') + 'embed=inline' if 'embed=' not in m.group(1) else m.group(1)
        return ('<figure class="embed demo"><div class="sl-embed" style="position:relative;padding-bottom:calc(47.50% + 25px);width:100%;height:0;transform:scale(1)">'
                f'<iframe loading="lazy" class="sl-demo" src="{e(src)}" name="sl-embed" title="Click-through demo" allow="fullscreen" allowfullscreen '
                'style="position:absolute;top:0;left:0;width:100%!important;height:100%!important;border:0;border-radius:10px;box-sizing:border-box;"></iframe>'
                '</div></figure>')
    def shot(m):
        src, cap = m.group(1), (m.group(2) or '').strip()
        cap_html = f'<figcaption>{e(cap)}</figcaption>' if cap else ''
        return (f'<figure class="shot"><a href="{e(src)}" target="_blank" rel="noopener" aria-label="Open full size">'
                f'<picture>{phone_source(src)}<img src="{e(src)}" alt="{e(cap or "Screenshot of e-CASS Web")}" loading="lazy"></picture></a>{cap_html}</figure>')
    # ':::screenshot images/file.png | Caption' becomes a framed screenshot
    text = re.sub(r'^:::screenshot\s+(\S+)\s*(?:\|\s*(.+))?$', shot, text, flags=re.M)
    text = re.sub(r'^:::video\s+(\S+)\s*$', video, text, flags=re.M)
    text = re.sub(r'^:::demo\s+(\S+)\s*$', demo, text, flags=re.M)
    return text


def md(text):
    text = embeds(text)
    # ':::highlight ... :::' becomes a light pink section
    text = re.sub(r':::highlight\n(.*?)\n:::', lambda m: '<div class="highlight" markdown="1">\n\n' + m.group(1) + '\n\n</div>', text, flags=re.S)
    # ':::callout ... :::' becomes a highlighted box
    text = re.sub(r':::callout\n(.*?)\n:::', lambda m: '<div class="callout" markdown="1">\n\n' + m.group(1) + '\n\n</div>', text, flags=re.S)
    return markdown.markdown(text, extensions=['md_in_html', 'sane_lists'])


def facts(meta, keys=None):
    rows = []
    for k, label in FACTS:
        v = meta.get(k)
        if not v or (keys and k not in keys):
            continue
        if k == 'video':
            val = f'<a href="{e(v)}" target="_blank" rel="noopener">Watch the video tip</a>'
        elif k == 'where' and meta.get('where link'):
            val = f'{e(v)}<br><a href="{e(meta["where link"])}" target="_blank" rel="noopener">Open it in e-CASS Web</a>'
        else:
            val = e(v)
        rows.append(f'<div><dt>{e(label)}</dt><dd>{val}</dd></div>')
    return rows


def day(d): return f'{d.day} {MONTHS[d.month-1][:3]}'
def long_date(d): return f'{d.day} {MONTHS[d.month-1]} {d.year}'


def nobreak(markup):
    return re.sub(r'>([^<]+)<', lambda m: '>' + m.group(1).replace('e-CASS', 'e\u2011CASS') + '<', markup)


def page(title, body, cls='', depth=0):
    body = nobreak(body)
    up = '../' * depth
    return f'''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{e(title)}</title>
<link rel="preload" href="{up}assets/fonts/Inter-ExtraBold.otf" as="font" type="font/otf" crossorigin>
<link rel="stylesheet" href="{up}assets/style.css?v={CSS_VERSION}">
</head>
<body class="{cls}">
{body}
</body>
</html>
'''


def build_index(entries, articles):
    counts = {t: sum(1 for m, _ in entries if m['type'] == t) for t in TYPES}
    tabs = [f'<button type="button" data-type="all" aria-pressed="true">All <span class="n">{len(entries)}</span></button>']
    tabs += [f'<button type="button" data-type="{t}" aria-pressed="false">{e(lab[1])} <span class="n">{counts[t]}</span></button>' for t, lab in TYPES.items()]
    groups, cur = [], None
    for meta, body in entries:
        key = (meta['date'].year, meta['date'].month)
        if key != cur:
            groups.append((key, [])); cur = key
        groups[-1][1].append((meta, body))
    out = []
    for (y, mth), items in groups:
        rows = []
        for meta, body in items:
            more = ''
            src = dict(articles.get(meta.get('article'), ({}, ''))[0]); src.update({k: v for k, v in meta.items() if k in dict(FACTS)})
            short = facts(src, SHORT_FACTS)
            if short:
                more += f'<dl class="facts-mini">{"".join(short)}</dl>'
            if meta.get('article'):
                more += f'<p><a class="more" href="articles/{e(meta["article"])}.html" target="_top">Read the full update {ARROW}</a></p>'
            rows.append(f'''<article class="entry" id="{e(meta['slug'])}" data-type="{meta['type']}">
<time datetime="{meta['date'].isoformat()}">{day(meta['date'])}</time>
<details>
<summary><span class="badge {meta['type']}">{TYPES[meta['type']][0]}</span><h3>{e(meta['title'])}</h3><span class="chev">{CHEV_DOWN}</span></summary>
<div class="body">{md(body)}{more}</div>
</details>
</article>''')
        out.append(f'<section class="group"><h2 class="month">{MONTHS[mth-1]} {y}</h2><div class="panel">' + '\n'.join(rows) + '</div></section>')
    body = f'''<main class="wrap">
<h1>e-CASS changelog</h1>
<p class="sub">New features, improvements and announcements in e-CASS.</p>
<div class="filters" role="group" aria-label="Show">{''.join(tabs)}</div>
{''.join(out)}
<p class="empty" role="status"></p>
</main>
<script>
(function(){{
  var tabs=[].slice.call(document.querySelectorAll('.filters button')),empty=document.querySelector('.empty');
  function show(t,push){{
    if(!tabs.some(function(b){{return b.dataset.type===t}}))t='all';
    tabs.forEach(function(b){{b.setAttribute('aria-pressed',b.dataset.type===t)}});
    var n=0;
    document.querySelectorAll('.group').forEach(function(g){{
      var vis=0;
      g.querySelectorAll('.entry').forEach(function(x){{var s=t==='all'||x.dataset.type===t;x.hidden=!s;if(s)vis++}});
      g.hidden=!vis;n+=vis;
    }});
    empty.style.display=n?'none':'block';
    if(!n){{var lab=tabs.filter(function(b){{return b.dataset.type===t}})[0].firstChild.textContent.trim().toLowerCase();empty.textContent='No '+lab+' yet. Choose All to see every update.'}}
    if(push){{var u=new URL(location.href);if(t==='all')u.searchParams.delete('type');else u.searchParams.set('type',t);history.replaceState(null,'',u)}}
    size();
  }}
  tabs.forEach(function(b){{b.addEventListener('click',function(){{show(b.dataset.type,true)}})}});
  // Let a parent page resize the iframe to fit
  function size(){{try{{parent.postMessage({{ecassChangelogHeight:document.documentElement.scrollHeight}},'*')}}catch(e){{}}}}
  document.querySelectorAll('details').forEach(function(d){{d.addEventListener('toggle',size)}});
  window.addEventListener('load',size);window.addEventListener('resize',size);
  show(new URLSearchParams(location.search).get('type')||'all',false);
  if(location.hash){{var t=document.getElementById(location.hash.slice(1));if(t&&t.querySelector('details')){{t.querySelector('details').open=true}}}}
}})();
</script>'''
    return page('e-CASS changelog', body)


def build_article(meta, body):
    t = meta['type']
    if re.search(r'^:::video\s', body, flags=re.M):
        meta = {k: v for k, v in meta.items() if k != 'video'}  # the video is already on the page
    rows = facts(meta)
    pink = f'<p class="pink"><b>Need a hand?</b> {e(meta.get("help") or DEFAULT_HELP)}</p>'
    storylane = '\n<script async src="https://js.storylane.io/js/v2/storylane.js"></script>' if ':::demo' in body else ''
    good_to_know = f'<section class="facts" aria-labelledby="gtk"><h2 id="gtk">More information</h2><dl>{"".join(rows)}</dl></section>' if rows else ''
    # ':::info' on its own line places the Info box there; otherwise it goes after the article
    placed = bool(re.search(r'^:::info\s*$', body, flags=re.M))
    body_html = md(re.sub(r'^:::info\s*$', '<!--INFO-->', body, flags=re.M)).replace('<!--INFO-->', good_to_know)
    html_body = f'''<header class="brand"><div class="in">
<img class="cam" src="../assets/logos/cambrian-blue.png" alt="Cambrian Alliance Group" width="140" height="34">
<span class="div" aria-hidden="true"></span>
<img class="ecass" src="../assets/logos/ecass-blue.png" alt="e-CASS" width="102" height="36">
</div></header>
<main class="wrap">
<a class="back" href="../index.html{'#' + e(meta['entry']) if meta.get('entry') else ''}">{BACK} All updates</a>
<p class="meta"><span class="badge {t}">{TYPES[t][0]}</span><time datetime="{meta['date'].isoformat()}">{long_date(meta['date'])}</time></p>
<h1>{e(meta['title'])}</h1>
<div class="prose">{body_html}</div>
{'' if placed else good_to_know}
{pink}{storylane}
</main>
<script>
(function(){{
  // Inside an iframe on the e-CASS Web site: drop the logo bar (the site already has it)
  // and tell the parent page how tall to make the frame.
  var framed=false;try{{framed=window.self!==window.top}}catch(e){{framed=true}}
  if(!framed)return;
  document.documentElement.classList.add('framed');
  function size(){{try{{parent.postMessage({{ecassChangelogHeight:document.documentElement.scrollHeight}},'*')}}catch(e){{}}}}
  window.addEventListener('load',size);window.addEventListener('resize',size);setTimeout(size,1500);
}})();
</script>'''
    return page(f"{meta['title']} | e-CASS", html_body, 'article', depth=1)


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'articles'))
    shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(OUT, 'assets'))
    articles = {}
    for f in sorted(os.listdir(os.path.join(ROOT, 'articles'))):
        if f.endswith('.md'):
            meta, body = read(os.path.join(ROOT, 'articles', f))
            if meta.get('hidden', '').lower() in ('yes', 'true'):
                continue  # kept as a record, never published
            articles[meta['slug']] = (meta, body)
    entries = []
    for f in sorted(os.listdir(os.path.join(ROOT, 'entries'))):
        if f.endswith('.md'):
            meta, body = read(os.path.join(ROOT, 'entries', f))
            if meta.get('hidden', '').lower() in ('yes', 'true'):
                continue  # kept as a record, never published
            if meta.get('article'):
                if meta['article'] not in articles:
                    sys.exit(f'entries/{f}: links to article "{meta["article"]}", but articles/{meta["article"]}.md does not exist')
                articles[meta['article']][0]['entry'] = meta['slug']  # the article's back link opens this entry
            entries.append((meta, body))
    if os.path.isdir(os.path.join(ROOT, 'articles', 'images')):
        shutil.copytree(os.path.join(ROOT, 'articles', 'images'), os.path.join(OUT, 'articles', 'images'))
    for slug, (meta, body) in articles.items():
        open(os.path.join(OUT, 'articles', slug + '.html'), 'w', encoding='utf-8').write(build_article(meta, body))
    entries.sort(key=lambda x: (x[0]['date'], x[0]['slug']), reverse=True)
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(build_index(entries, articles))
    open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nDisallow: /\n')
    print(f'Built {len(entries)} updates and {len(articles)} articles')


if __name__ == '__main__':
    main()
