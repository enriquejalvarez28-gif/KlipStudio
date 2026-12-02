"""
KLIP — component renderer.

Every component the site draws lives here, in one place. The build script
turns data/*.json into complete HTML with these, so a crawler receives the
finished page and the browser does not have to assemble it.

This replaces the old client-side renderers. There is one renderer, not two.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AR = '<span class="ar" aria-hidden="true">&#8594;</span>'

with open(os.path.join(ROOT, 'build', 'icons.json'), encoding='utf-8') as fh:
    _MAPS = json.load(fh)
ICON = _MAPS['icons']
SOCIAL = _MAPS['socials']


# ---------------------------------------------------------------- helpers
def esc(s):
    return (str('' if s is None else s)
            .replace('&', '&amp;').replace('<', '&lt;')
            .replace('>', '&gt;').replace('"', '&quot;'))


def ext(href):
    return ' target="_blank" rel="noopener"' if re.match(r'^https?:', str(href or ''), re.I) else ''


def act(o):
    """A CTA points at a url, the booking modal, Calendly or the photographer list."""
    if not o:
        return {'href': '#', 'attr': ''}
    if o.get('booking'):
        attr = ' data-booking="%s"' % esc(o['booking'])
        if o.get('provider'):
            attr += ' data-provider="%s"' % esc(o['provider'])
        return {'href': BOOKING_BASE or '#', 'attr': attr}
    if o.get('consult'):
        topic = o['consult'] if isinstance(o['consult'], str) else '1'
        return {'href': '#contact', 'attr': ' data-consult="%s"' % esc(topic)}
    if o.get('photographers'):
        return {'href': '#photography', 'attr': ' data-photographers="1"'}
    href = o.get('href') or '#'
    return {'href': href, 'attr': ext(href)}


BOOKING_BASE = ''


def btn(o, cls='btn--solid'):
    """A CTA. Where a mobileLabel exists the phone gets the short form and
    the desktop keeps the fuller supporting label — both are in the HTML and
    CSS swaps them, so no layout shift and both are crawlable."""
    if not o:
        return ''
    a = act(o)
    label = esc(o.get('label', ''))
    short = o.get('mobileLabel')
    text = ('<span class="lbl-full">%s</span><span class="lbl-short">%s</span>'
            % (label, esc(short))) if short else label
    return ('<a class="btn %s" href="%s"%s>%s %s</a>'
            % (cls, esc(a['href']), a['attr'], text, AR))


def icon(name):
    paths = ICON.get(name, '')
    if not paths:
        return ''
    # One family: 24x24, 1.9px stroke, rounded joins, near-black by default
    # with a single red accent group per icon (KLIP_CHANGE §8).
    return ('<svg class="ki" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" '
            'aria-hidden="true">%s</svg>' % paths)


def headline(lines_, punct=None):
    """The last line takes the red KLIP dot."""
    l = list(lines_ or [])
    last = esc(l.pop() if l else '')
    out = ''.join('<span class="ln"><span>%s</span></span>' % esc(x) for x in l)
    dot = ('<span class="dot dot--q">?</span>' if punct == '?'
           else '<span class="dot">.</span>')
    return out + '<span class="ln"><span>%s%s</span></span>' % (last, dot)


def lines(arr):
    return '<br>'.join(esc(x) for x in (arr or []))


WEBP = set()


SRCSET = {}


def pic(src, alt='', attrs='', sizes=None):
    """WebP only where one exists — a missing <source> breaks the image —
    plus the smaller widths from tools/make-sizes.py, so a phone downloads a
    480px file rather than a desktop one."""
    tag = '<img src="%s" alt="%s" %s>' % (esc(src), esc(alt or ''), attrs)
    if not re.search(r'\.jpe?g$', str(src or ''), re.I):
        return tag
    webp = re.sub(r'\.jpe?g$', '.webp', src, flags=re.I)
    if WEBP and os.path.basename(webp) not in WEBP:
        return tag
    entries = SRCSET.get(src)
    if entries:
        srcset = ', '.join('%s %dw' % (esc(u), w) for w, u in entries)
        return ('<picture><source srcset="%s" sizes="%s" type="image/webp">%s</picture>'
                % (srcset, esc(sizes or '(max-width:760px) 100vw, 50vw'), tag))
    return ('<picture><source srcset="%s" type="image/webp">%s</picture>'
            % (esc(webp), tag))


def ctas(list_, styles=None):
    styles = styles or ['btn--solid', 'btn--ghost']
    return ''.join(btn(c, styles[i] if i < len(styles) else styles[-1])
                   for i, c in enumerate(list_ or []))


# ------------------------------------------------------------ page blocks
def head_block(b, dark=False):
    if not b.get('headline') and not b.get('eyebrow'):
        return ''
    od = ' on-dark' if dark else ''
    out = '<div class="sec-head rv"><div class="titles">'
    if b.get('eyebrow'):
        out += '<p class="eyebrow%s fade">%s</p>' % (od, esc(b['eyebrow']))
    if b.get('headline'):
        out += '<h2>%s</h2>' % headline(b['headline'])
    out += '</div><div class="aside%s">' % (' right' if b.get('asideRight') else '')
    if b.get('body'):
        out += '<p class="lede%s fade">%s</p>' % (od, esc(b['body']))
    if b.get('cta'):
        out += btn(b['cta'], 'btn--ghost' if dark else 'btn--outline')
    return out + '</div></div>'


def pagehero(b, D):
    out = '<section class="pagehero" id="top">'
    if b.get('image'):
        # A page hero is full-bleed and tall on a phone, wide on a desktop, so
        # the same photo is cropped two very different ways. 'focal' says which
        # part must survive both - without it the stylesheet's 60% centre can
        # crop a wide shot down to whatever happens to sit on the right.
        focal = (' style="object-position:%s"' % esc(b['focal'])) if b.get('focal') else ''
        out += ('<div class="bg">%s</div><div class="scrim" aria-hidden="true"></div>'
                % pic(b['image'], b.get('imageAlt', ''),
                      'fetchpriority="high" width="1600" height="900"' + focal))
    out += '<div class="wrap rv">'
    if b.get('eyebrow'):
        out += '<p class="eyebrow on-dark fade">%s</p>' % esc(b['eyebrow'])
    out += '<h1>%s</h1>' % headline(b.get('headline') or [])
    if b.get('body'):
        out += '<p class="lede on-dark fade" style="margin-top:20px">%s</p>' % esc(b['body'])
    if b.get('ctas'):
        out += '<div class="hero-actions">%s</div>' % ctas(b['ctas'])
    return out + '</div></section>'


def editorial(b, D):
    """A list of services. The `services` variant gives each one a number,
    an outcome line and a card weight, so nine services stop reading as
    nine identical text boxes (KLIP_GLOBAL §5)."""
    # The Media page listed all nine services as full cards - number, icon,
    # outcome and a paragraph each, 3.5 phone screens - and then explained
    # the same nine in full sections directly underneath. The 'jump' variant
    # is that block doing its real job: an index that gets you to the one you
    # came for. The selling copy stays in the section it belongs to.
    if b.get('variant') == 'jump':
        items = ''.join(
            '<li class="fade"><a href="%s">%s<span>%s</span></a></li>'
            % (esc(i.get('href') or '#'), icon(i.get('icon', '')),
               esc(i.get('title', '')))
            for i in (b.get('items') or []))
        return ('<section class="sec sec--grid"%s><div class="wrap">%s'
                '<ul class="svc-list rv">%s</ul></div></section>'
                % (' id="%s"' % esc(b['id']) if b.get('id') else '',
                   head_block(b), items))

    if b.get('variant') == 'services':
        items = ''
        for n, i in enumerate(b.get('items') or [], 1):
            tag = 'a' if i.get('href') else 'div'
            href = ' href="%s"' % esc(i['href']) if i.get('href') else ''
            cls = 'k-card svc-card fade' + (' k-card--premium' if i.get('featured') else '')
            # LEARN MORE appears only when the card really deep-links to a
            # service section, so it never promises depth that is not there.
            more = ('<span class="svc-more">Learn More %s</span>' % AR) \
                if i.get('href') else ''
            items += ('<%s class="%s"%s><div class="svc-top">'
                      '<span class="k-num">%02d</span>%s</div>'
                      '<h3>%s</h3>%s<p>%s</p>%s</%s>'
                      % (tag, cls, href, n, icon(i.get('icon', '')),
                         esc(i.get('title', '')),
                         '<p class="k-outcome">%s</p>' % esc(i['outcome'])
                         if i.get('outcome') else '',
                         esc(i.get('text', '')), more, tag))
        return ('<section class="sec sec--grid"%s><div class="wrap">%s'
                '<div class="svc-cards rv">%s</div></div></section>'
                % (' id="%s"' % esc(b['id']) if b.get('id') else '',
                   head_block(b), items))

    items = ''
    for i in (b.get('items') or []):
        tag = 'a' if i.get('href') else 'div'
        href = ' href="%s"' % esc(i['href']) if i.get('href') else ''
        items += ('<%s class="svc fade"%s>%s<h3>%s</h3><p>%s</p></%s>'
                  % (tag, href, icon(i.get('icon', '')), esc(i.get('title', '')),
                     esc(i.get('text', '')), tag))
    return ('<section class="sec sec--paper"%s><div class="wrap">%s'
            '<div class="svc-grid rv">%s</div></div></section>'
            % (' id="%s"' % esc(b['id']) if b.get('id') else '', head_block(b), items))


def room_gallery_button(anchor, D, label='View Studio Photos'):
    """A VIEW PHOTOS control for a room's gallery, usable from any page.

    Returns '' while that room has no extra views, so the Photography page
    never shows a button that opens a single picture.
    """
    for r in ((D.get('studio') or {}).get('rooms') or []):
        if r.get('anchor') != anchor:
            continue
        gal = [g for g in (r.get('gallery') or []) if g.get('image')]
        if not gal:
            return ''
        name = r.get('name') or ''
        shots = [[r.get('image', ''), r.get('imageAlt') or name]] + \
                [[g['image'], g.get('alt') or name] for g in gal]
        return ('<button type="button" class="view-photos view-photos--inline" '
                'data-gallery="%s" data-gallery-name="%s">'
                '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                'stroke-width="1.5" aria-hidden="true"><rect x="3" y="5" width="18" '
                'height="14" rx="1.5"/><circle cx="8.5" cy="10" r="1.5"/>'
                '<path d="M21 16l-5-5-5 5-2-2-6 5"/></svg>%s '
                '<span class="vp-n">%d</span></button>'
                % (esc(json.dumps(shots)), esc(name), esc(label), len(shots)))
    return ''


def split(b, D):
    gal_btn = room_gallery_button(b['roomGallery'], D,
                                  b.get('roomGalleryLabel') or 'View Studio Photos') \
        if b.get('roomGallery') else ''
    # A split figure is tall beside the copy on a desktop and a short wide
    # strip above it on a phone, so one photograph is cropped two ways. A
    # group shot centred by default loses every face on the phone crop;
    # 'focal' moves the crop, exactly as it does on a page hero.
    focal = (' style="object-position:%s"' % esc(b['focal'])) if b.get('focal') else ''
    fig = '<figure%s>%s%s</figure>' % (
        ' class="has-gallery"' if gal_btn else '',
        pic(b.get('image', ''), b.get('imageAlt', ''),
            'loading="lazy" decoding="async" width="1200" height="800"' + focal),
        gal_btn.replace('view-photos--inline', '') if gal_btn else '')
    copy = '<div class="studio-copy">'
    if b.get('eyebrow'):
        copy += '<p class="eyebrow fade">%s</p>' % esc(b['eyebrow'])
    copy += '<h2>%s</h2>' % headline(b.get('headline') or [])
    if b.get('body'):
        copy += '<p class="lede fade">%s</p>' % esc(b['body'])
    if b.get('points'):
        copy += '<div class="why-points">' + ''.join(
            '<div class="why-point fade"><b>%s</b><span>%s</span></div>'
            % (esc(p.get('title', '')), esc(p.get('text', ''))) for p in b['points']) + '</div>'
    if b.get('ctas'):
        copy += '<div class="photo-actions">%s</div>' % ctas(b['ctas'], ['btn--dark', 'btn--outline'])
    copy += '</div>'
    return ('<section%s style="background:var(--paper)"><div class="studio-split rv">%s</div></section>'
            % (' id="%s"' % esc(b['id']) if b.get('id') else '',
               (copy + fig) if b.get('reverse') else (fig + copy)))


def cards(b, D):
    portrait = b.get('ratio') == 'portrait'
    items = ''
    for i in (b.get('items') or []):
        a = act(i)
        if portrait:
            # A card with nowhere to go is not a link. The amenities on the
            # Studio page are descriptions - the makeup room, the wardrobe
            # wall, the audio board - and they were rendered as anchors
            # with href="#", so clicking one looked deliberate and threw
            # the visitor back to the top of the page. Six of them.
            live = a['href'] and a['href'] != '#'
            tag, attrs = ('a', ' href="%s"%s' % (esc(a['href']), a['attr'])) \
                if live else ('div', '')
            items += ('<%s class="ind fade"%s>%s<figcaption><b>%s</b>%s</figcaption></%s>'
                      % (tag, attrs,
                         pic(i.get('image', ''), i.get('title', ''),
                             'loading="lazy" decoding="async" width="720" height="900"'),
                         esc(i.get('title', '')),
                         '<span>%s</span>' % esc(i['sub']) if i.get('sub') else '',
                         tag))
        else:
            items += ('<a class="room fade" href="%s"%s><div class="room-img">%s</div>'
                      '<h3>%s</h3>%s</a>'
                      % (esc(a['href']), a['attr'],
                         pic(i.get('image', ''), i.get('title', ''),
                             'loading="lazy" decoding="async" width="820" height="640"'),
                         esc(i.get('title', '')),
                         '<span>%s</span>' % esc(i['sub']) if i.get('sub') else ''))
    style = '' if portrait else 'grid-template-columns:repeat(%s,minmax(0,1fr))' % (b.get('cols') or 4)
    # The portrait grid is shared with Industries, which legitimately has six
    # tiles. Four items must not be stretched across a six-column grid, so the
    # count travels with the markup and the stylesheet picks the right shape.
    cls = 'ind-grid' if portrait else 'rooms'
    if portrait:
        cls += ' ind-grid--n%d' % min(len(b.get('items') or []), 6)
    return ('<section class="sec sec--paper"%s><div class="wrap">%s'
            '<div class="%s rv" style="%s">%s</div></div></section>'
            % (' id="%s"' % esc(b['id']) if b.get('id') else '', head_block(b),
               cls, style, items))


LIGHT_MODES = ('sec--paper', 'sec--warm', 'sec--grid', '')
DARK_MODES = ('sec--dark', 'sec--image', 'sec--band', 'sec--ink')


def assign_modes(html):
    """Enforce the global rhythm rule after the page is built.

    KLIP_GLOBAL §2: no more than two light sections back to back, and
    adjacent sections should not repeat the same mode by default. Doing
    this on the finished markup rather than per block means a page cannot
    drift out of rhythm when someone reorders sections in /admin — the
    rule is applied to whatever order the page ends up in.

    A section that already names a dark mode, or carries its own explicit
    mode, is left exactly as it is. Only the undifferentiated light ones
    get alternated, and only between paper, warm and grid, so this never
    changes a colour the brand has decided on.
    """
    parts = re.split(r'(<section[^>]*>)', html)
    run = 0
    cycle = ('sec--paper', 'sec--warm', 'sec--grid')
    at = 0
    for i, chunk in enumerate(parts):
        if not chunk.startswith('<section'):
            continue
        if any(m in chunk for m in DARK_MODES):
            run = 0
            continue
        if 'sec--keep' in chunk:
            run = 0
            continue
        # A section carrying an inline background has already decided what
        # it is, and an inline style beats a class — adding a dark mode to
        # it would set white text on a light background. Leave it alone.
        if re.search(r'style="[^"]*background', chunk):
            run += 1
            continue
        run += 1
        # Break a run of light sections with a charcoal band — but only on a
        # short section. Promoting a room block or a nine-card grid to a dark
        # band would cost far more in legibility than the rhythm is worth, so
        # the break lands on a small section or not at all.
        body_len = len(parts[i + 1]) if i + 1 < len(parts) else 0
        if run >= 3 and body_len < 2600:
            want = 'sec--band'
            run = 0
        else:
            want = cycle[at % len(cycle)]
            at += 1
        for m in ('sec--paper', 'sec--warm', 'sec--grid'):
            if m in chunk:
                chunk = chunk.replace(m, want)
                break
        else:
            chunk = chunk.replace('class="sec', 'class="sec %s' % want, 1)
        parts[i] = chunk
    return ''.join(parts)


def shot_urls(src):
    """(full, phone, thumb) for one gallery photo.

    The gallery used to hand the browser the 2000px original for the big
    view and again for the thumbnail strip, which on a phone meant several
    megabytes to look at four pictures. The resized WebP set already exists
    (tools/make-sizes.py), so point each job at the right width: 1600 for a
    desktop lightbox, 768 for a phone, 480 for a 64px thumbnail. Anything
    without a resized set falls back to the original, so a photo added in
    /admin before the sizes are generated still works.
    """
    entries = SRCSET.get(src) or []
    by_w = {w: u for w, u in entries}

    def pick(*widths):
        for w in widths:
            if w in by_w:
                return by_w[w]
        return src

    return pick(1600, 1200), pick(768, 480, 1200), pick(480, 768)


def room_shots(r):
    """The gallery for a room: its cover first, then the extra views.

    One source for both pages (KLIP_FIX §3) — the homepage and the Studio
    page call this same function, so a gallery edited in /admin changes both
    and the two can never drift apart.

    Each shot is [full, alt, thumb, phone]: the alt stays in slot 1 because
    the gallery script already reads it there, and the two extra widths are
    appended so older behaviour is unchanged when they are absent.
    """
    name = r.get('name') or ''
    if not r.get('image'):
        return []
    gal = [g for g in (r.get('gallery') or []) if g.get('image')]
    # The cover counts as the first photo, so every room with a picture has
    # a gallery and the control is never missing (KLIP_CHANGE §5: required
    # on Home and Studio, no exceptions). The count on the button is the
    # real number, so a room still waiting on its shoot says so honestly.
    raw = ([[r.get('image', ''), r.get('imageAlt') or name]]
           + [[g['image'], g.get('alt') or name] for g in gal])
    out = []
    for src, alt in raw:
        full, phone, thumb = shot_urls(src)
        out.append([full, alt, thumb, phone])
    return out


def view_photos_btn(r, cls='vp-btn'):
    """VIEW PHOTOS as a real button, sized to be noticed, with the photo
    count on it. Returns '' only when the room has no photograph at all,
    so a room that has been shot always offers its gallery."""
    shots = room_shots(r)
    if not shots:
        return ''
    name = r.get('name') or ''
    return ('<button type="button" class="%s" data-gallery="%s" '
            'data-gallery-name="%s" data-track="view_photos" data-track-room="%s">'
            '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="1.6" aria-hidden="true"><rect x="3" y="5" width="18" '
            'height="14" rx="1.5"/><circle cx="8.5" cy="10" r="1.5"/>'
            '<path d="M21 16l-5-5-5 5-2-2-6 5"/></svg>'
            '<span>View Photos</span><span class="vp-n">%d</span></button>'
            % (cls, esc(json.dumps(shots)), esc(name), esc(name), len(shots)))


def room_media(r, href, extra_attrs=''):
    """The room photo. It opens the gallery when there is one to open, and
    otherwise goes to the room detail — the photo is never a dead end and
    never sends someone to booking before they have seen the space."""
    name = r.get('name') or ''
    img = pic(r.get('image', ''), r.get('imageAlt') or name, extra_attrs)
    shots = room_shots(r)
    if shots:
        return ('<button type="button" class="room-img room-img--gal" '
                'data-gallery="%s" data-gallery-name="%s" data-track="view_photos" '
                'data-track-room="%s" aria-label="View photos of %s">%s</button>'
                % (esc(json.dumps(shots)), esc(name), esc(name), esc(name), img))
    return ('<a class="room-img" href="%s" aria-label="%s">%s</a>'
            % (esc(href), esc(name), img))


def rooms(b, D):
    """Image-led room blocks, photo dominant, sides alternating."""
    lst = b.get('items')
    if lst is None and b.get('source') == 'studio.rooms':
        lst = (D.get('studio') or {}).get('rooms')
    # `only` narrows a shared room list to the rooms a page is about, so the
    # Podcast page can show the podcast room from the same single source
    # rather than a second copy of the data that can drift out of step.
    if b.get('only'):
        keep = set(b['only'])
        lst = [r for r in (lst or []) if r.get('anchor') in keep]
    # A room switched off in /admin disappears everywhere it is drawn.
    lst = [r for r in (lst or []) if r.get('active', True)]
    out = ('<section class="sec sec--paper"%s><div class="wrap">%s</div>'
           % (' id="%s"' % esc(b['id']) if b.get('id') else '', head_block(b)))
    for i, r in enumerate(lst or []):
        a = act(r)
        rev = (i % 2 == 1)
        name = r.get('name') or r.get('title') or ''
        # Gallery: the cover plus whatever extra views the room has. The
        # VIEW PHOTOS control only appears once there is more than the cover,
        # so a room awaiting its shoot never shows a button that opens one
        # picture. Sources go in a data attribute, not <img> tags, so nothing
        # downloads until the gallery is opened.
        # The big image opens the gallery; it never jumps to booking before
        # the visitor has seen the space (KLIP_FIX §2).
        dfoc = (' style="object-position:%s"' % esc(r['focalDesktop'])) \
            if r.get('focalDesktop') else ''
        href_detail = '#%s' % esc(r['anchor']) if r.get('anchor') else '#rooms'
        fig = '<figure class="room-fig">%s</figure>' % room_media(
            r, href_detail,
            'loading="lazy" decoding="async" width="1600" height="900"' + dfoc)
        copy = '<div class="studio-copy">'
        copy += ('<p class="room-no fade"><span>%02d</span>%s</p>'
                 % (i + 1, esc(r.get('role') or '')))
        copy += '<h2>%s</h2>' % headline([name])
        summary = r.get('summary') or r.get('sub')
        if summary:
            copy += '<p class="lede fade">%s</p>' % esc(summary)
        if r.get('detail'):
            copy += '<p class="room-detail fade">%s</p>' % esc(r['detail'])
        # A price is shown only when it is filled in AND switched on, so a
        # rate can be recorded in the CMS before it is public.
        if r.get('showPrice') and (r.get('promoPrice') or r.get('startingPrice')):
            if r.get('promoPrice') and r.get('startingPrice'):
                copy += ('<p class="room-price fade"><s>%s</s> <b>%s</b></p>'
                         % (esc(r['startingPrice']), esc(r['promoPrice'])))
            else:
                copy += ('<p class="room-price fade">From <b>%s</b></p>'
                         % esc(r.get('promoPrice') or r['startingPrice']))
        if r.get('capabilities'):
            copy += '<ul class="room-caps fade">%s</ul>' % ''.join(
                '<li>%s</li>' % esc(c) for c in r['capabilities'])
        # VIEW PHOTOS sits beside the booking action as a real button, not
        # as small text and not hidden inside the image (KLIP_FIX §2/§5).
        vp = view_photos_btn(r, 'vp-btn vp-btn--lg')
        copy += ('<div class="room-actions">%s<a class="btn btn--dark" href="%s"%s '
                 'data-track="book_room" data-track-room="%s">%s %s</a></div></div>'
                 % (vp, esc(a['href']), a['attr'], esc(name),
                    esc(r.get('cta') or 'Book Room'), AR))
        anchor = r.get('anchor')
        out += ('<div class="studio-split studio-split--room%s rv"%s>%s</div>'
                % (' is-rev' if rev else '',
                   ' id="%s"' % esc(anchor) if anchor else '',
                   (copy + fig) if rev else (fig + copy)))
    return out + '</section>'


def portfolio(b, D):
    """The full Work page: filters, with reels two-up and landscape full width."""
    filters = ''
    if b.get('filters'):
        filters = '<div class="work-filters" role="group" aria-label="Filter work">' + ''.join(
            '<button type="button" data-filter="%s" aria-pressed="%s">%s</button>'
            % (esc(f['key']), 'true' if i == 0 else 'false', esc(f['label']))
            for i, f in enumerate(b['filters'])) + '</div>'
    items = ''
    for i in (b.get('items') or []):
        a = act(i)
        fmt = i.get('format') or 'landscape'
        # A piece of work with a video opens it here rather than linking
        # away. Reels KLIP hosts itself count: a client reel that never went
        # to YouTube is still the work, and this is where it is shown.
        vid = ''
        if i.get('video'):
            vid = ' data-video="%s"' % esc(i['video'])
            if i.get('videoWebm'):
                vid += ' data-video-webm="%s"' % esc(i['videoWebm'])
            if i.get('poster'):
                vid += ' data-poster="%s"' % esc(i['poster'])
            if fmt == 'reel':
                vid += ' data-orient="portrait"'
        prev = ''
        if i.get('preview') or i.get('previewMp4'):
            prev = (' data-preview="%s" data-preview-mp4="%s"'
                    % (esc(i.get('preview', '')), esc(i.get('previewMp4', ''))))
        items += ('<a class="w fade w--%s" href="%s"%s%s%s data-category="%s">%s'
                  '<span class="w-cap"><em>%s</em><h3>%s</h3></span></a>'
                  % (esc(fmt), esc(a['href']), a['attr'], vid, prev,
                     esc(i.get('category', '')),
                     pic(i.get('image', ''), i.get('title', ''),
                         'loading="lazy" decoding="async" '
                         # A reel poster is 9:16. Declaring 1200x800 for it
                         # makes the browser reserve a landscape box and then
                         # reflow when the real picture lands.
                         + ('width="1080" height="1920"' if fmt == 'reel'
                            else 'width="1200" height="800"')),
                     esc(i.get('sub', '')), esc(i.get('title', ''))))
    return ('<section class="sec sec--paper"%s><div class="wrap">%s%s'
            '<div class="work-grid work-grid--all rv" id="work-grid">%s</div></div></section>'
            % (' id="%s"' % esc(b['id']) if b.get('id') else '', head_block(b), filters, items))


def steps(b, D):
    items = ''.join(
        '<div class="step fade"><b>%02d</b><h3>%s</h3><p>%s</p></div>'
        % (n + 1, esc(i.get('title', '')), esc(i.get('text', '')))
        for n, i in enumerate(b.get('items') or []))
    return ('<section class="sec sec--dark"%s><div class="wrap">%s'
            '<div class="steps rv">%s</div></div></section>'
            % (' id="%s"' % esc(b['id']) if b.get('id') else '', head_block(b, True), items))


def facts(b, D):
    items = ''.join(
        '<div class="why-point fade"><b>%s</b><span>%s</span></div>'
        % (esc(i.get('title', '')), i.get('html') or esc(i.get('text', '')))
        for i in (b.get('items') or []))
    return ('<section class="sec sec--paper"%s><div class="wrap">%s'
            '<div class="why-points rv" style="max-width:860px">%s</div></div></section>'
            % (' id="%s"' % esc(b['id']) if b.get('id') else '', head_block(b), items))


def clips(b, D):
    """FULL EPISODES and SHORT CLIPS as two labelled sections.

    Episodes are 16:9 and ride the auto-advance rail; clips are 9:16, two to
    a row on a phone, and are never auto-scrolled. A list with no `kind` on
    its items is treated as episodes, so older data keeps working.
    """
    items = b.get('items') or []
    eps = [c for c in items if (c.get('kind') or 'episode') == 'episode']
    cl = [c for c in items if (c.get('kind') or 'episode') == 'clip']

    def card(c, kind):
        prev = ''
        if c.get('preview') or c.get('previewMp4'):
            prev = (' data-preview="%s" data-preview-mp4="%s"'
                    % (esc(c.get('preview', '')), esc(c.get('previewMp4', ''))))
        # A clip is shot 9:16. The player has to know that before it opens,
        # or a vertical video plays as a thin strip inside a 16:9 black box.
        orient = ' data-orient="portrait"' if kind == 'clip' else ''
        return ('<a class="pod pod--%s fade" href="%s"%s%s%s><div class="pod-thumb">%s</div>'
                '<div class="pod-meta"><div><span class="label">%s</span><h3>%s</h3></div>%s</div></a>'
                % (kind, esc(c.get('video') or '#'),
                   ' data-video="%s"' % esc(c['video']) if c.get('video') else '', prev,
                   orient,
                   # The size hint has to match the shape of the card, or the
                   # browser reserves a 16:9 box for a 9:16 thumbnail and the
                   # row jumps once the image lands.
                   pic(c.get('image', ''), c.get('title', ''),
                       'loading="lazy" decoding="async" '
                       + ('width="1080" height="1920"' if kind == 'clip'
                          else 'width="1000" height="700"')),
                   esc(c.get('show', '')), esc(c.get('title', '')),
                   '<span class="pod-time">%s</span>' % esc(c['time']) if c.get('time') else ''))

    # The column count follows the item count. Two episodes in a four-column
    # grid leave half the row empty, which is the desktop dead space the
    # master doc calls out; two of four columns is a gap, two of two is a
    # layout.
    body = head_block(b)
    if eps:
        body += ('<p class="rail-label" id="full-episodes">%s</p>'
                 '<div class="pod-grid pod-grid--eps pod-n%d rv" id="episode-rail">%s</div>'
                 % (esc(b.get('episodesLabel', 'Full Episodes')), min(len(eps), 4),
                    ''.join(card(c, 'episode') for c in eps)))
    if cl:
        body += ('<p class="rail-label" id="short-clips">%s</p>'
                 '<div class="pod-clips pod-n%d rv">%s</div>'
                 % (esc(b.get('clipsLabel', 'Short Clips')), min(len(cl), 4),
                    ''.join(card(c, 'clip') for c in cl)))
    return ('<section class="sec sec--paper"%s><div class="wrap">%s</div></section>'
            % (' id="%s"' % esc(b['id']) if b.get('id') else '', body))


def faq(b, D):
    """Questions and answers as real HTML — <details> so it is keyboard
    accessible and open-able without JavaScript, and so a crawler reads
    every answer whether or not it is expanded. No layout jump: the
    accordion grows in place."""
    src = (D.get('faq') or {}) if b.get('source') == 'faq' else b
    items = src.get('items') or b.get('items') or []
    if not items:
        return ''
    b = dict(b, eyebrow=b.get('eyebrow') or src.get('eyebrow'),
             headline=b.get('headline') or src.get('headline'))
    rows = ''.join(
        '<details class="faq-item fade"%s><summary><span>%s</span>'
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
        'aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg></summary>'
        '<div class="faq-a"><p>%s</p></div></details>'
        % (' open' if i == 0 else '', esc(q.get('q', '')), esc(q.get('a', '')))
        for i, q in enumerate(items))
    return ('<section class="sec sec--paper"%s><div class="wrap">%s'
            '<div class="faq rv">%s</div></div></section>'
            % (' id="%s"' % esc(b['id']) if b.get('id') else '', head_block(b), rows))


def duo(b, D):
    """Two equal primary paths side by side — Book a Photographer and Rent
    the Photo Studio. Both are revenue paths, so neither panel is styled as
    secondary: same size, same weight, same button prominence. 50/50 on
    desktop and iPad landscape, stacked full width on a phone."""
    panels = ''
    for p in (b.get('panels') or []):
        a = act(p.get('cta'))
        media = ''
        if p.get('image'):
            media = '<div class="duo-img">%s</div>' % pic(
                p['image'], p.get('imageAlt') or p.get('title', ''),
                'loading="lazy" decoding="async" width="1200" height="900"')
        # Only verified inclusions are listed. An unverified amenity is left
        # out rather than hedged — a bullet on a booking page reads as a
        # promise, not a maybe.
        pts = [x for x in (p.get('points') or [])
               if (x.get('verified') if isinstance(x, dict) else True)]
        lis = ''.join('<li>%s</li>'
                      % esc(x.get('label') if isinstance(x, dict) else x)
                      for x in pts)
        panels += ('<div class="duo-panel fade">%s<div class="duo-copy">'
                   '<p class="eyebrow">%s</p><h3>%s</h3><p class="duo-text">%s</p>'
                   '%s<a class="btn btn--dark" href="%s"%s>%s %s</a></div></div>'
                   % (media, esc(p.get('eyebrow', '')), esc(p.get('title', '')),
                      esc(p.get('text', '')),
                      '<ul class="duo-pts">%s</ul>' % lis if lis else '',
                      esc(a['href']), a['attr'],
                      esc((p.get('cta') or {}).get('label', '')), AR))
    return ('<section class="sec sec--paper"%s><div class="wrap">%s'
            '<div class="duo rv">%s</div></div></section>'
            % (' id="%s"' % esc(b['id']) if b.get('id') else '', head_block(b), panels))


def portfolio_urls(p):
    """A photographer's portfolio as a plain list of image paths.

    /admin writes this list as objects — [{"image": "img/x.jpg"}] — because
    the field has a named sub-field, but the gallery takes [url, alt] pairs.
    Both shapes are accepted so a portfolio typed by hand as bare strings
    works too, and anything empty or malformed is dropped rather than
    reaching the page as "[object Object]".
    """
    out = []
    for g in (p.get('portfolio') or []):
        u = g.get('image') if isinstance(g, dict) else g
        if u and isinstance(u, str):
            out.append(u)
    return out


def photographers(b, D):
    """Real photographer cards. A profile is public when it is active, not
    marked temp, and carries the three things a visitor is choosing between:
    a name, a headshot and a bio. That is what "approved" means, and it is
    entirely in KLIP's hands — placeholder names can live in the CMS without
    ever reaching a visitor.

    The SimplyBook provider id is deliberately NOT part of that test. It
    controls one thing: whether the button can open that photographer's own
    calendar. A profile with no id still shows, and its button books a
    photography session the normal way rather than claiming to hold a named
    photographer KLIP cannot actually route to. So profiles can go live
    before the booking ids exist, and sharpen when they arrive.

    First Available stays a small separate option beside them.

    When nothing is approved yet the section does not simply collapse to a
    stray sentence: it says plainly that profiles are on the way and keeps
    First Available as the working path, because a visitor who came to pick
    a photographer needs to know what happened and still be able to book.
    """
    P = (D.get('photographers') or {})
    people = [p for p in (P.get('items') or [])
              if p.get('active') and not p.get('temp')
              and p.get('name') and p.get('headshot') and p.get('bio')]

    cards = ''
    for p in people:
        a = act({'booking': p.get('booking'), 'provider': p.get('providerId')})
        # Only promise a named photographer when the booking can actually
        # reach that photographer.
        if p.get('providerId') and p.get('name'):
            label = 'Book With %s' % p['name'].split()[0]
        else:
            label = 'Book A Session'
        shots = portfolio_urls(p)
        work = ''
        if shots:
            work = ('<button type="button" class="pg-work" data-gallery="%s" '
                    'data-gallery-name="%s">View Work <span class="vp-n">%d</span>'
                    '</button>'
                    % (esc(json.dumps([[u, '%s — work' % p.get('name', '')]
                                       for u in shots])),
                       esc(p.get('name', '')), len(shots)))
        cards += ('<article class="pg-card fade"><div class="pg-shot">%s</div>'
                  '<div class="pg-body"><h3>%s</h3><p class="pg-spec">%s</p>'
                  '<p class="pg-bio">%s</p><div class="pg-acts">'
                  '<a class="btn btn--dark" href="%s"%s>%s %s</a>%s</div></div></article>'
                  % (pic(p.get('headshot', ''), p.get('name', ''),
                         'loading="lazy" decoding="async" width="800" height="1000"'),
                     esc(p.get('name', '')), esc(p.get('specialties', '')),
                     esc(p.get('bio', '')), esc(a['href']), a['attr'],
                     esc(label), AR, work))

    fa = P.get('firstAvailable') or {}
    aside = ''
    if fa:
        fa_act = act({'booking': fa.get('booking')})
        aside = ('<div class="pg-first fade"><div><p class="eyebrow">%s</p>'
                 '<p>%s</p></div><a class="btn btn--outline" href="%s"%s>%s %s</a></div>'
                 % (esc(fa.get('title', 'First Available')), esc(fa.get('text', '')),
                    esc(fa_act['href']), fa_act['attr'],
                    esc(fa.get('cta', 'Find A Time')), AR))

    note = ('<p class="pg-note fade">%s</p>' % esc(P['intro'])) if P.get('intro') else ''
    body = head_block(b)
    if cards:
        body += '<div class="pg-grid rv">%s</div>%s%s' % (cards, note, aside)
    else:
        # No approved profiles yet. Say so, rather than leaving a heading
        # above nothing — which reads as a broken page, not a pending one.
        # The wording lives in /admin so it can be changed without a build.
        pending = P.get('pendingNote') or (
            'Individual photographer profiles are being finalised. '
            'Book First Available and KLIP will confirm your photographer '
            'before the session.')
        body += ('<div class="pg-pending fade"><p>%s</p></div>%s%s'
                 % (esc(pending), note, aside))
    return ('<section class="sec sec--paper"%s><div class="wrap">%s</div></section>'
            % (' id="%s"' % esc(b['id']) if b.get('id') else '', body))


def tiers(b, D):
    """The service ladder, four visibly different weights (KLIP_GLOBAL §7):
        01 Self-Service  warm-gray
        02 Technician    white + red top rule
        03 Full-Service  thicker border + BEST VALUE flag
        04 Premium       charcoal, white type

    A tier is published only when it is active, and a price only when it
    has actually been filled in — an empty price shows nothing rather than
    a placeholder, because SimplyBook is the source of truth.
    """
    src = (D.get('podcastPage') or {}).get(b.get('source') or '', {}) \
        if b.get('source') else b
    items = [t for t in (src.get('items') or []) if t.get('active')]
    if not items:
        return ''
    # weight by position, overridden by an explicit bestValue flag
    weights = ['', 'k-card--priority', 'k-card--featured', 'k-card--premium']
    cards = ''
    for n, t in enumerate(items):
        a = act({'booking': t['booking']}) if t.get('booking') else \
            act({'consult': 'podcast'})
        weight = weights[n] if n < len(weights) else ''
        if t.get('bestValue'):
            weight = 'k-card--featured'
        # "From" is added here rather than typed into the CMS, so every
        # tier reads the same way and /admin holds a bare amount.
        #
        # The element is emitted even with no price, empty. The four cards
        # share the grid's rows (see .tier-grid subgrid in klip.css) so the
        # prices line up at one height, and that only holds while every
        # card has the same number of rows. A card that dropped its price
        # element would pull its own includes and button up a row.
        if t.get('price'):
            price = ('<p class="k-price"><span class="k-from">From</span>%s</p>'
                     % esc(t['price']))
        else:
            price = '<p class="k-price"></p>'
        inc = ''.join('<li>%s</li>' % esc(i) for i in (t.get('includes') or [])[:6])
        btn_cls = 'btn--solid' if 'premium' in weight else 'btn--dark'
        cards += ('<article class="k-card tier fade %s">%s'
                  '<span class="k-num">%02d</span><h3>%s</h3>'
                  '<p class="tier-pos">%s</p>%s<ul class="tier-inc">%s</ul>'
                  '<a class="btn %s" href="%s"%s>%s %s</a></article>'
                  % (weight,
                     '<span class="k-flag">Best Value</span>'
                     if t.get('bestValue') else '',
                     n + 1, esc(t.get('name', '')), esc(t.get('positioning', '')),
                     price, inc, btn_cls, esc(a['href']), a['attr'],
                     esc(t.get('cta') or 'Book Room'), AR))
    note = ('<p class="tier-note fade">%s</p>' % esc(src['note'])) if src.get('note') else ''
    head = head_block(dict(b, eyebrow=b.get('eyebrow') or src.get('eyebrow'),
                           headline=b.get('headline') or src.get('headline'),
                           body=b.get('body') or src.get('body')))
    return ('<section class="sec sec--warm"%s><div class="wrap">%s'
            '<div class="tier-grid tier-n%d rv">%s</div>%s</div></section>'
            % (' id="%s"' % esc(b['id']) if b.get('id') else '', head,
               min(len(items), 4), cards, note))


def checklist(b, D):
    """Three structured modules rather than one open field of checkmarks
    (KLIP_GLOBAL §7). An item with offered=false is left out entirely, and
    a module whose items are all off does not render — a visitor reads a
    service list as a list of promises.
    """
    src = (D.get('podcastPage') or {}).get(b.get('source') or '', {}) \
        if b.get('source') else b

    mods = ''
    for n, m in enumerate(src.get('modules') or [], 1):
        on = [i for i in (m.get('items') or []) if i.get('offered')]
        if not on:
            continue
        lis = ''.join(
            '<li><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="2" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/>'
            '</svg><span>%s</span></li>' % esc(i.get('label', '')) for i in on)
        mods += ('<article class="k-card mod fade"><span class="k-num">%02d</span>'
                 '<h3>%s</h3><p>%s</p><ul class="mod-list">%s</ul></article>'
                 % (n, esc(m.get('title', '')), esc(m.get('text', '')), lis))

    if not mods:
        # older flat list, still supported
        items = [i for i in (src.get('items') or []) if i.get('offered')]
        if not items:
            return ''
        mods = ''.join(
            '<li class="fade"><svg viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="1.8" aria-hidden="true">'
            '<path d="M5 12.5l4.5 4.5L19 7.5"/></svg><span>%s</span></li>'
            % esc(i.get('label', '')) for i in items)
        mods = '<ul class="chk">%s</ul>' % mods
        wrap_cls = ''
    else:
        wrap_cls = 'mod-grid'

    cta = ''
    if src.get('cta'):
        cta = '<div class="chk-cta">%s</div>' % btn(src['cta'], 'btn--dark')
    head = head_block(dict(b, eyebrow=b.get('eyebrow') or src.get('eyebrow'),
                           headline=b.get('headline') or src.get('headline'),
                           body=b.get('body') or src.get('body')))
    mode = b.get('mode') or 'sec--grid'
    return ('<section class="sec %s"%s><div class="wrap">%s'
            '<div class="%s rv">%s</div>%s</div></section>'
            % (mode, ' id="%s"' % esc(b['id']) if b.get('id') else '',
               head, wrap_cls, mods, cta))


def reviews(b, D):
    """Real Google reviews. The rating, the count, the names and the words
    are transcribed from the live Google listing and edited in /admin —
    nothing here is written for the site, because an invented review is
    the one piece of copy that can cost a real business its standing."""
    src = D.get('reviews') or {}
    items = src.get('items') or []
    if not items:
        return ''
    stars = '<span class="rv-stars" aria-hidden="true">%s</span>' % ('&#9733;' * 5)
    cards_html = ''.join(
        '<figure class="rv-card"><blockquote>%s</blockquote>'
        '<figcaption>%s</figcaption></figure>'
        % (esc(i.get('quote', '')), esc(i.get('name', '')))
        for i in items)
    link = ''
    if src.get('linkUrl'):
        link = ('<a class="link rv-link" href="%s" target="_blank" rel="noopener">'
                '%s<span class="ar">&#8594;</span></a>'
                % (esc(src['linkUrl']), esc(src.get('linkLabel', 'Read the reviews'))))
    return ('<section class="sec sec--paper rv-sec" id="reviews"><div class="wrap">'
            '%s'
            '<div class="rv-score">%s<p class="rv-num"><strong>%s</strong> from %s '
            'Google reviews</p>%s</div>'
            '<div class="rv-grid">%s</div>'
            '</div></section>'
            % (head_block(src),
               stars, esc(src.get('rating', '')), esc(src.get('count', '')),
               link, cards_html))


def note_panel(b, D):
    """A single optional offer, such as host support. Hidden until offered."""
    src = (D.get('podcastPage') or {}).get(b.get('source') or '', {}) \
        if b.get('source') else b
    if not src.get('offered'):
        return ''
    return ('<section class="sec sec--paper"%s><div class="wrap">'
            '<div class="note-panel rv"><div><h3>%s</h3><p>%s</p></div>%s</div>'
            '</div></section>'
            % (' id="%s"' % esc(b['id']) if b.get('id') else '',
               esc(src.get('title', '')), esc(src.get('text', '')),
               btn(src.get('cta'), 'btn--outline') if src.get('cta') else ''))


def service_depth(b, D):
    """One real section per service (KLIP_CHANGE §2-§4).

    Each answers the five questions the brief lists: what it is, what KLIP
    does, why it helps, what it can include, and the next step. The visual
    mode rotates through the approved treatments so nine sections do not
    become nine identical white boxes — the mode travels with the service
    in the CMS rather than being hard-coded here.
    """
    MS = D.get('mediaServices') or {}
    items = [x for x in (MS.get('items') or []) if x.get('active', True)]
    if not items:
        return ''
    out = ''
    # One CTA per service meant the same sentence nine times down one page.
    # On a phone the sticky bar at the bottom already carries Let's Talk at
    # all times, so the inline ask only needs to exist where someone is
    # likely to stop: the first section and the last.
    cta_at = {1, len(items)}
    for n, sv in enumerate(items, 1):
        mode = sv.get('mode') or 'sec--warm'
        dark = mode in ('sec--dark', 'sec--image', 'sec--band', 'sec--ink')
        a = act({'consult': sv.get('consult') or '1'})
        does = ''.join('<li>%s</li>' % esc(x) for x in (sv.get('does') or []))
        bg = ''
        if mode == 'sec--image' and sv.get('image'):
            bg = '<div class="sec-bg">%s</div>' % pic(
                sv['image'], sv.get('imageAlt', ''),
                'loading="lazy" decoding="async" width="1600" height="900"')
        out += (
            # sec--keep: the mode is the owner's choice in the CMS, so the
            # global rhythm rule must not reassign it.
            '<section class="sec sv-sec sec--keep %s" id="%s"><div class="wrap">%s'
            '<div class="sv-head rv">'
            '<div class="sv-id"><span class="sv-n">%02d</span>%s</div>'
            '<div class="sv-title"><h2>%s</h2>'
            '<p class="sv-outcome">%s</p></div></div>'
            '<div class="sv-body rv">'
            '<div class="sv-why"><p class="sv-label">Why it helps</p><p>%s</p>%s</div>'
            '<div class="sv-does"><p class="sv-label">What it can include</p>'
            '<ul>%s</ul></div></div></div></section>'
            % (mode, esc(sv['slug']), bg, n, icon(sv.get('icon', '')),
               esc(sv['title']), esc(sv.get('outcome', '')),
               esc(sv.get('why', '')),
               ('<a class="btn %s" href="%s"%s>%s %s</a>'
                % ('btn--solid' if dark else 'btn--dark',
                   esc(a['href']), a['attr'],
                   esc(sv.get('ctaLabel') or "Let's Talk About This"), AR))
               if n in cta_at else '',
               does))
    return out


def visibility(b, D):
    V = D['visibility']
    return ('<section class="sec sec--paper" id="visibility"><div class="wrap"><div class="vis-panel rv">'
            '<div class="vis-head"><div><h2 style="color:#fff">%s</h2>'
            '<p class="lede on-dark fade" style="margin-top:16px">%s</p></div>'
            '<p class="vis-micro fade">%s</p></div>'
            '<form class="vis-form fade" id="vis-form" novalidate>'
            '<label class="skip" for="vis-url">Your website address</label>'
            '<input id="vis-url" name="url" type="text" inputmode="url" autocomplete="url" placeholder="%s">'
            '<button type="submit" id="vis-go">%s %s</button></form>'
            '<p class="vis-note fade">%s</p>'
            '<div class="vis-out" id="vis-out" aria-live="polite"></div></div></div></section>'
            % (headline(V['headline'], '?'), esc(V.get('sub', '')), esc(V.get('microLabel', '')),
               esc(V.get('placeholder', '')), esc(V.get('button', '')), AR,
               esc(V.get('disclaimer', ''))))


def cta(b, D):
    C = D['finalCta']
    return ('<section class="final" id="contact"><div class="bg">%s</div>'
            '<div class="scrim" aria-hidden="true"></div>'
            '<div class="wrap rv"><p class="eyebrow on-dark fade">%s</p><h2>%s</h2>'
            '<div class="final-actions">%s</div></div></section>'
            % (pic(b.get('image') or C['image'], C.get('imageAlt', ''),
                   'loading="lazy" decoding="async" width="1800" height="1000"'),
               esc(b.get('eyebrow') or C.get('eyebrow', '')),
               headline([b.get('headline') or C.get('headline', '')]),
               ctas(b.get('ctas') or [C.get('primaryCta'), C.get('secondaryCta')])))


def offer_band(b, D):
    """A limited-time offer given weight of its own.

    This was a notePanel - the lowest of the five card weights - and
    assign_modes then promoted that white note card onto a charcoal
    band, so a $600 package read as an empty red stripe with a footnote
    sitting on it. Here the unit price carries the hierarchy, the
    compare-at and the saving sit beside it, and the end date is stated
    rather than implied. See OFFER BAND in klip.css.

    sec--keep: this block has already decided its own mode, so the
    global rhythm rule must not reassign it. Hidden until offered, so
    an expired promotion is switched off rather than deleted.
    """
    if not b.get('offered'):
        return ''
    rows = ''
    for r in (b.get('rows') or []):
        val = ('<s>%s</s>' % esc(r['was'])) if r.get('was') else esc(r.get('value', ''))
        note = ('<em>%s</em>' % esc(r['note'])) if r.get('note') else ''
        rows += ('<div class="offer-row"><dt>%s</dt><dd>%s%s</dd></div>'
                 % (esc(r.get('label', '')), val, note))
    flag = ''
    if b.get('flag') or b.get('deadline'):
        flag = ('<p class="offer-flag">%s%s</p>'
                % (('<span>%s</span>' % esc(b['flag'])) if b.get('flag') else '',
                   esc(b.get('deadline', ''))))
    return ('<section class="sec sec--keep offer-sec"%s><div class="wrap">'
            '<div class="offer rv">'
            '<div class="offer-lead">%s'
            '<p class="offer-price"><span class="offer-num">%s</span>'
            '<span class="offer-unit">%s</span></p>'
            '<h2 class="offer-h">%s<span class="dot">.</span></h2></div>'
            '<div class="offer-terms"><dl class="offer-math">%s</dl>%s%s%s</div>'
            '</div></div></section>'
            % (' id="%s"' % esc(b['id']) if b.get('id') else '',
               flag,
               esc(b.get('price', '')),
               esc(b.get('unit', '')),
               lines(b.get('headline')),
               rows,
               ('<p class="offer-save">%s</p>' % esc(b['save'])) if b.get('save') else '',
               btn(b.get('cta'), 'btn--solid') if b.get('cta') else '',
               ('<p class="offer-fine">%s</p>' % esc(b['fine'])) if b.get('fine') else ''))


BLOCKS = {'pagehero': pagehero, 'editorial': editorial, 'split': split, 'cards': cards,
          'rooms': rooms, 'portfolio': portfolio, 'steps': steps, 'facts': facts,
          'clips': clips, 'visibility': visibility, 'cta': cta,
          'faq': faq, 'duo': duo, 'photographers': photographers,
          'tiers': tiers, 'checklist': checklist, 'notePanel': note_panel,
          'offerBand': offer_band,
          'serviceDepth': service_depth, 'reviews': reviews}


def render_blocks(blocks, D):
    return ''.join(BLOCKS[b['type']](b, D) for b in (blocks or []) if b.get('type') in BLOCKS)
