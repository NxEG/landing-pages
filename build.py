#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the landing-pages site into docs/ from catalog.json + content/*.py"""
import json, os, sys, shutil, random, importlib.util, html, re

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'docs')
BASE = 'https://nxeg.github.io/landing-pages'
PATH = '/landing-pages'

CAT = json.load(open(os.path.join(ROOT, 'catalog.json'), encoding='utf-8'))

# ---------------------------------------------------------------- content
def load_pages():
    pages = {}
    cdir = os.path.join(ROOT, 'content')
    for fn in sorted(os.listdir(cdir)):
        if not fn.endswith('.py') or fn.startswith('_'):
            continue
        spec = importlib.util.spec_from_file_location(fn[:-3], os.path.join(cdir, fn))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        pages.update(mod.PAGES)
    return pages

# ---------------------------------------------------------------- art
def art_svg(seed, c1, c2, variant):
    r = random.Random(seed)
    w, h = 800, 600
    gid = 'g' + str(abs(hash(seed)) % 99999)
    shapes = []
    if variant == 'rings':
        for i in range(7):
            cx = 120 + r.randint(0, 620); cy = 120 + r.randint(0, 380)
            rad = 40 + r.randint(0, 210)
            op = round(0.16 + r.random() * 0.38, 2)
            col = c1 if i % 2 == 0 else c2
            shapes.append(f'<circle cx="{cx}" cy="{cy}" r="{rad}" fill="none" stroke="{col}" stroke-width="{r.choice([2,3,5])}" opacity="{op}"/>')
        shapes.append(f'<circle cx="{r.randint(300,520)}" cy="{r.randint(180,380)}" r="86" fill="{c1}" opacity=".22"/>')
    elif variant == 'grid':
        n = 9
        for i in range(n):
            for j in range(n):
                x, y = 90 + i * 74, 60 + j * 56
                if r.random() < .28:
                    col = c1 if r.random() < .5 else c2
                    s = r.choice([16, 24, 34])
                    shapes.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="7" fill="{col}" opacity="{round(.15+r.random()*.45,2)}" transform="rotate({r.choice([0,0,0,45])} {x} {y})"/>')
        shapes.append(f'<rect x="150" y="150" width="500" height="300" rx="26" fill="none" stroke="{c1}" stroke-width="2" opacity=".35"/>')
    elif variant == 'wave':
        for k in range(5):
            y0 = 150 + k * 74
            d = f'M0 {y0} C 200 {y0 - 90}, 380 {y0 + 90}, 560 {y0} S 760 {y0 - 60}, 800 {y0}'
            col = c1 if k % 2 == 0 else c2
            shapes.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{r.choice([2,3,4])}" opacity="{round(.18+k*.06,2)}"/>')
        shapes.append(f'<circle cx="640" cy="150" r="70" fill="{c2}" opacity=".16"/>')
    elif variant == 'stack':
        for k in range(4):
            x, y = 150 + k * 46, 130 + k * 34
            col = c1 if k % 2 == 0 else c2
            shapes.append(f'<rect x="{x}" y="{y}" width="330" height="330" rx="30" fill="#ffffff" opacity=".85" transform="rotate({-12 + k * 8} {x + 165} {y + 165})"/>')
            shapes.append(f'<rect x="{x}" y="{y}" width="330" height="330" rx="30" fill="none" stroke="{col}" stroke-width="2" opacity=".5" transform="rotate({-12 + k * 8} {x + 165} {y + 165})"/>')
    else:  # blob
        for k in range(4):
            col = c1 if k % 2 == 0 else c2
            pts = []
            cx, cy = r.randint(220, 600), r.randint(160, 440)
            for a in range(0, 360, 45):
                import math
                rad = 70 + r.randint(0, 90)
                pts.append(f'{cx + rad * math.cos(math.radians(a)):.0f},{cy + rad * math.sin(math.radians(a)):.0f}')
            shapes.append(f'<polygon points="{" ".join(pts)}" fill="{col}" opacity="{round(.14+r.random()*.18,2)}"/>')
    return (f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice" role="img" aria-label="">'
            f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{c1}" stop-opacity=".14"/><stop offset="1" stop-color="{c2}" stop-opacity=".10"/>'
            f'</linearGradient></defs><rect width="{w}" height="{h}" fill="#f6f7fa"/>'
            f'<rect width="{w}" height="{h}" fill="url(#{gid})"/>' + ''.join(shapes) + '</svg>')

# ---------------------------------------------------------------- helpers

AR_DIGITS = str.maketrans('\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669', '0123456789')

def validate_prices():
    errs = []
    def check(label, usd, sar):
        if abs(float(sar) - float(usd) * 3.75) > 1.0:
            errs.append(f'{label}: SAR {sar} is not USD {usd} x 3.75 (diff {abs(float(sar) - float(usd) * 3.75):.2f})')
    for slug, it in CAT['items'].items():
        for k in ('anchor_ar', 'anchor_en', 'anchor_unit'):
            if k in it:
                errs.append(f'{slug}: strike-through anchor present ({k}) — anchors are not allowed')
        check(slug, it['usd'], it['sar'])
        for pk in (it.get('packages') or []):
            check(f'{slug}/{pk["key"]}', pk['usd'], pk['sar'])
    if errs:
        raise SystemExit('PRICE ERRORS:\n  ' + '\n  '.join(errs))

SERVICE_SUBS = {
    'custom-live-wallpaper': ('\u062a\u0635\u0645\u064a\u0645 \u0645\u062e\u0635\u0635', 'Custom design'),
    'seo-service': ('\u062e\u062f\u0645\u0627\u062a \u0627\u0644\u0633\u064a\u0648', 'SEO services'),
    'backlinks': ('\u062e\u062f\u0645\u0627\u062a \u0627\u0644\u0631\u0648\u0627\u0628\u0637', 'Link building'),
    'app-development': ('\u062a\u0637\u0648\u064a\u0631 \u0627\u0644\u062a\u0637\u0628\u064a\u0642\u0627\u062a', 'App development'),
    'wordpress-site': ('\u0628\u0646\u0627\u0621 \u0627\u0644\u0645\u0648\u0627\u0642\u0639', 'Website builds'),
    'github-site': ('\u0628\u0646\u0627\u0621 \u0627\u0644\u0645\u0648\u0627\u0642\u0639', 'Website builds'),
    'ebook-service': ('\u062a\u0635\u0645\u064a\u0645 \u0627\u0644\u0643\u062a\u0628', 'Book design'),
    'branding': ('\u0627\u0644\u0647\u0648\u064a\u0629 \u0627\u0644\u0628\u0635\u0631\u064a\u0629', 'Brand identity'),
}

def esc(s):
    return html.escape(s or '')

def paypal_form(page, lang, amount, label, cls='btn-pay', currency='USD'):
    item = esc(page[lang]['h1'].replace('\n', ' '))[:120]
    return f'''<form action="https://www.paypal.com/cgi-bin/webscr" method="post" target="_blank" rel="noopener">
  <input type="hidden" name="cmd" value="_xclick">
  <input type="hidden" name="business" value="{CAT['business']}">
  <input type="hidden" name="item_name" value="{item}">
  <input type="hidden" name="item_number" value="{page['slug']}">
  <input type="hidden" name="amount" value="{amount:.2f}">
  <input type="hidden" name="currency_code" value="{currency}">
  <input type="hidden" name="no_shipping" value="1">
  <input type="hidden" name="no_note" value="0">
  <input type="hidden" name="charset" value="utf-8">
  <input type="hidden" name="return" value="{BASE}/thank-you/">
  <input type="hidden" name="cancel_return" value="{BASE}{page['path']}">
  <button type="submit" class="{cls}"><span class="pp">PayPal</span> — {esc(label)}</button>
</form>'''

def money(lang, item):
    # The Arabic page prices in riyals and the English page in dollars, as Ahmed set it.
    # The riyal amount is an approximation of the dollar charge, and price_html says so
    # in one line next to it.
    if lang == 'ar':
        v = item['sar']
        txt = f"{v:,} \u0631.\u0633"
    else:
        v = item['usd']
        txt = ("$%d" % v) if float(v).is_integer() else ("$%.2f" % v)
    if item.get('from'):
        txt = ('\u0645\u0646 ' if lang == 'ar' else 'From ') + txt
    return txt

# ---------------------------------------------------------------- price slots
# One switch for every price on the site: catalog.json -> "price_mode".
#   "live"        -> the price in catalog.json is shown and charged.
#   "placeholder" -> every price renders as "— ريال" / "— USD" with
#                    data-price-placeholder, and buy buttons fall back to email.
PRICE_MODE = CAT.get('price_mode', 'live')
PLACEHOLDER_CUR = {'ar': 'ريال', 'en': 'USD'}

# One switch for every buy button: catalog.json -> "checkout".
#   "open"   -> the PayPal button charges the price in catalog.json.
#   "closed" -> no money can be taken: every CTA asks the buyer to message us,
#               and the delivery details are agreed before anyone pays.
CHECKOUT = CAT.get('checkout', 'closed')
CLOSED_NOTE = {'ar': 'الطلب بالمراسلة دلوقتي — بنأكد التفاصيل وطريقة التسليم قبل أي دفع',
               'en': 'Orders by email for now — details and delivery are agreed before any payment'}

def checkout_open():
    return CHECKOUT == 'open'

def price_ready(item):
    if PRICE_MODE != 'live' or not item:
        return False
    return item.get('usd') is not None and item.get('sar') is not None

APPROX_NOTE = {'ar': 'التحصيل بيتم بالدولار، والمبلغ بالريال تقريبي',
               'en': 'charged in USD'}


def price_html(lang, item, approx=True):
    # Arabic page: the riyal price is the primary price, with one small line saying the
    # charge is in USD and the riyal amount is approximate. English page: dollars.
    key = 'sar' if lang == 'ar' else 'usd'
    if price_ready(item):
        out = f'<span data-price="{key}">{esc(money(lang, item))}</span>'
        if lang == 'ar' and approx:
            out += (' <span class="fx-approx" data-price-note="usd">'
                    + esc(APPROX_NOTE['ar']) + '</span>')
        return out
    return f'<span class="price-ph" data-price-placeholder="{key}">— {PLACEHOLDER_CUR[lang]}</span>'

CLOSED_LABEL = {'ar': 'اطلب — وبنأكد التفاصيل', 'en': 'Order — details confirmed first'}
LINK_NOTE = {'ar': 'الدفع بيتم على صفحة الدفع الرسمية — والتفاصيل والتسليم موضحين قبل الدفع',
             'en': 'Payment is on the official checkout page — details and delivery are shown before you pay'}

def ask_price_btn(page, lang, cls='btn btn-pay'):
    _h1 = re.sub(r'<[^>]+>', '', page[lang]['h1']).replace('\n', ' ')
    subj = esc(('طلب: ' if lang == 'ar' else 'Order: ') + ' '.join(_h1.split()))
    if not checkout_open():
        label = CLOSED_LABEL[lang]
    else:
        label = page[lang].get('cta_pending') or ('اطلب السعر' if lang == 'ar' else 'Ask for the price')
    return f'<a class="{cls}" href="mailto:{CAT["business"]}?subject={subj}">{esc(label)}</a>'

def payment_link_for(item):
    # Per-product checkout link from catalog.json -> items[<key>].payment_link.
    # Empty means the product has no checkout: the page keeps the closed CTA.
    return (item or {}).get('payment_link', '').strip()


def buy_button(page, lang, item, cls='btn btn-pay'):
    link = payment_link_for(item)
    if link:
        return (f'<a class="{cls}" href="{esc(link)}" target="_blank" rel="noopener">'
                f'{esc(page[lang]["cta"])}</a>')
    if price_ready(item) and checkout_open():
        return paypal_form(page, lang, item['usd'], page[lang]['cta'], cls)
    return ask_price_btn(page, lang, cls)


def buy_block(page, lang, compact=False):
    item = CAT['items'].get(page.get('price_key', ''), {})
    note = item.get('note_' + lang) or ''
    link = payment_link_for(item)
    pend_note = ('\u0627\u0644\u0633\u0639\u0631 \u0627\u0644\u0646\u0647\u0627\u0626\u064a \u064a\u064f\u0624\u0643\u0651\u062f \u0642\u0628\u0644 \u0627\u0644\u062f\u0641\u0639' if lang == 'ar'
                 else 'The final price is confirmed before payment')
    cls = '' if price_ready(item) else ' price-pending'
    shown_note = note or ('' if price_ready(item) else pend_note)
    price = (f'<div class="price{cls}"><b>{price_html(lang, item)}</b></div>'
             f'<div class="price-note">{esc(shown_note)}</div>')
    if link:
        form = buy_button(page, lang, item, 'btn btn-pay btn-block')
        methods = ''
        charge_note = f'<div class="charge-note">{esc(LINK_NOTE[lang])}</div>'
    elif price_ready(item) and checkout_open():
        # legacy single-switch PayPal path: unused while catalog "checkout" is closed
        form = buy_button(page, lang, item, 'btn btn-pay')
        methods = '<div class="pay-methods">Visa \u00b7 Mastercard \u00b7 PayPal \u00b7 Apple Pay</div>'
        charge_note = ''
    else:
        form = ask_price_btn(page, lang, 'btn btn-mail btn-block')
        methods = ''
        charge_note = f'<div class="charge-note">{esc(CLOSED_NOTE[lang])}</div>'
    return f'''<div class="buycard" id="buy">{price}{form}{charge_note}{methods}
<div class="buy-note">{esc(page[lang]["guarantee"])}</div></div>'''


def sec_packages(page, lang):
    item = CAT['items'].get(page.get('price_key', ''), {})
    pk = item.get('packages')
    if not pk or 'packages' not in page:
        return ''
    pd = page['packages'][lang]
    cards = []
    for p in pk:
        feats = ''.join(f'<li><span class="tick">\u2713</span><span>{esc(x)}</span></li>' for x in pd[p['key']]['items'])
        price_line = f'<div class="pkg-price"><b>{price_html(lang, p, approx=False)}</b></div>'
        pkg_btn = (paypal_form(page, lang, p['usd'], pd[p['key']]['cta'], 'btn btn-pay')
                   if (price_ready(p) and checkout_open()) else ask_price_btn(page, lang, 'btn btn-pay'))
        cards.append(f'''<div class="pkg"><h3>{esc(pd[p['key']]['name'])}</h3>
<p class="pkg-for">{esc(p['for_' + lang])}</p>{price_line}
<ul class="pkg-list">{feats}</ul>
{pkg_btn}</div>''')
    return (f'<section class="sec-surface" id="packages"><div class="wrap"><div class="sec-head center">'
            f'<h2>{esc(pd["title"])}</h2><p>{esc(pd["sub"])}</p></div>'
            f'<div class="pkgs">{"".join(cards)}</div>'
            f'<p class="fx-note">{esc(pd["fx_note"])}</p></div></section>')


COPY_LABEL = '\u0627\u0646\u0633\u062e \u0627\u0644\u0643\u0648\u062f'

def code_box(page, lang):
    c = page.get('code')
    if not c:
        return ''
    links = ''.join(f'<a class="btn btn-primary" href="{x["url"]}" target="_blank" rel="noopener nofollow">{esc(x["t"])}</a>' for x in c['links'])
    return (f'<div class="codebox"><div class="code-label">{esc(c["label"])}</div>'
            f'<div class="code-row"><span class="code">{esc(c["code"])}</span>'
            f'<button type="button" class="btn btn-dark copy-btn" data-code="{esc(c["code"])}">{COPY_LABEL}</button></div>'
            f'<div class="code-note">{esc(c["note"])}</div><div class="code-links">{links}</div></div>')

def sec_code(page, lang):
    if not page.get('code'):
        return ''
    d = page[lang]
    return (f'<section class="sec-tight" id="code"><div class="wrap narrow" style="text-align:center">'
            f'<h2 style="font-size:clamp(22px,3vw,32px)">{esc(d["code_title"])}</h2>'
            f'{code_box(page, lang)}</div></section>')

def sec_intro(page, lang):
    d = page[lang]
    paras = ''.join(f'<p>{esc(p)}</p>' for p in d['intro'])
    return f'<section class="sec-tight"><div class="wrap narrow" style="text-align:start">{paras}</div></section>'

def sec_features(page, lang):
    d = page[lang]
    if 'features' not in d:
        return ''
    cards = ''.join(
        f'<div class="card"><div class="ico">{i+1}</div><h3>{esc(f["t"])}</h3><p>{esc(f["d"])}</p></div>'
        for i, f in enumerate(d['features']))
    return (f'<section id="what" class="sec-surface"><div class="wrap">'
            f'<div class="sec-head"><h2>{esc(d["features_title"])}</h2><p>{esc(d["features_sub"])}</p></div>'
            f'<div class="cards c3">{cards}</div></div></section>')

def sec_inside(page, lang):
    d = page[lang]
    if 'inside' not in d:
        return ''
    items = ''.join(f'<li><span class="tick">✓</span><span>{esc(x)}</span></li>' for x in d['inside']['items'])
    return (f'<section><div class="wrap split"><div><div class="sec-head" style="margin-bottom:24px">'
            f'<h2>{esc(d["inside"]["title"])}</h2><p>{esc(d["inside"]["sub"])}</p></div></div>'
            f'<div><ul class="inside-list">{items}</ul></div></div></section>')

def sec_forwhom(page, lang):
    d = page[lang]
    if 'forwhom' not in d:
        return ''
    items = ''.join(f'<li><span class="tick">✓</span><span>{esc(x)}</span></li>' for x in d['forwhom']['items'])
    return (f'<section class="sec-surface"><div class="wrap narrow">'
            f'<div class="sec-head"><h2>{esc(d["forwhom"]["title"])}</h2></div>'
            f'<ul class="inside-list">{items}</ul></div></section>')

def sec_steps(page, lang):
    d = page[lang]
    if 'steps' not in d:
        return ''
    steps = ''.join(f'<div class="step"><div class="n">{i+1}</div><h3>{esc(s["t"])}</h3><p>{esc(s["d"])}</p></div>'
                    for i, s in enumerate(d['steps']))
    return (f'<section><div class="wrap"><div class="sec-head"><h2>{esc(d["steps_title"])}</h2></div>'
            f'<div class="steps">{steps}</div></div></section>')

def sec_faq(page, lang):
    d = page[lang]
    if 'faq' not in d:
        return ''
    items = ''.join(f'<details class="faq-item" open><summary>{esc(q["q"])}</summary><div class="a">{esc(q["a"])}</div></details>'
                    for q in d['faq'])
    return (f'<section id="faq" class="sec-surface"><div class="wrap"><div class="sec-head"><h2>{esc(d["faq_title"])}</h2></div>'
            f'<div class="faq">{items}</div></div></section>')

def sec_stats(page, lang):
    if 'stats' not in page[lang]:
        return ''
    st = ''.join(f'<div class="stat"><b>{esc(s["v"])}</b><span>{esc(s["l"])}</span></div>' for s in page[lang]['stats'])
    return f'<section class="sec-tight"><div class="wrap"><div class="stats">{st}</div></div></section>'

def sec_quote(page, lang):
    if 'quote' not in page[lang]:
        return ''
    q = page[lang]['quote']
    return f'<section class="sec-tight"><div class="wrap narrow"><blockquote class="quote">{esc(q["text"])}<cite>{esc(q["cite"])}</cite></blockquote></div></section>'

def sec_proof(page, lang):
    imgs = page.get('proof_images') or []
    if not imgs:
        return ''
    d = page[lang]
    cells = ''.join(f'<figure style="margin:0"><img src="{PATH}/assets/img/{i["f"]}" alt="{esc(i["alt_" + lang])}" loading="lazy">'
                    f'<figcaption class="proof-cap">{esc(i["cap_" + lang])}</figcaption></figure>' for i in imgs)
    return (f'<section><div class="wrap"><div class="sec-head"><h2>{esc(d["proof_title"])}</h2><p>{esc(d["proof_sub"])}</p></div>'
            f'<div class="proof">{cells}</div></div></section>')


def sec_gallery(page, lang):
    g = page.get('gallery')
    if not g:
        return ''
    d = page[lang]
    def cell(i):
        w = i.get('w', 1200); h = i.get('h', 900)
        return (f'<figure class="wall-card"><img src="{PATH}/assets/img/{i["f"]}" alt="{esc(i["alt_" + lang])}" '
                f'width="{w}" height="{h}" loading="lazy">'
                f'<figcaption class="proof-cap">{esc(i["cap_" + lang])}</figcaption></figure>')
    widest = max(i.get('w', 1200) for i in g)
    cls = 'proof one' if len(g) == 1 else ('proof wall big' if widest >= 160 else 'proof wall')
    cells = ''.join(cell(i) for i in g)
    return (f'<section id="inside"><div class="wrap"><div class="sec-head"><h2>{esc(d["gallery_title"])}</h2><p>{esc(d["gallery_sub"])}</p></div>'
            f'<div class="{cls}">{cells}</div></div></section>')

def sec_final(page, lang):
    d = page[lang]
    return (f'<section><div class="wrap"><div class="final"><h2>{esc(d["final"]["h"])}</h2><p>{esc(d["final"]["p"])}</p>'
            f'<div class="hero-cta"><a class="btn btn-primary" href="#buy">{esc(d["cta"])}</a></div></div></div></section>')

def sec_related(page, lang, pages):
    rel = page.get('related') or []
    cards = []
    for slug in rel:
        p = pages.get(slug)
        if not p:
            continue
        href = f'{PATH}{p["path"]}' + ('' if p['langs'] == ['ar'] else ('/en/' if lang == 'en' else '/'))
        cards.append(f'<a class="hub-card" href="{href}"><span class="k">{esc(p[lang]["kind_label"])}</span>'
                     f'<h3>{esc(p[lang]["card_title"])}</h3><p>{esc(p[lang]["card_desc"])}</p></a>')
    if not cards:
        return ''
    title = 'صفحات أخرى قد تهمك' if lang == 'ar' else 'Other pages you may want'
    return f'<section class="sec-tight"><div class="wrap"><div class="sec-head"><h2>{title}</h2></div><div class="cards c3">{"".join(cards)}</div></div></section>'

def hero(page, lang):
    d = page[lang]
    v = page['hero_variant']
    bullets = ''.join(f'<li><span class="tick">✓</span><span>{esc(b)}</span></li>' for b in d['bullets'])
    art = '' if page['kind'] == 'offer' else art_block(page, lang)
    buy = code_box(page, lang) if page['kind'] == 'offer' else buy_block(page, lang)
    cta = f'<a class="btn btn-primary" href="#buy">{esc(d["cta"])}</a><a class="btn btn-ghost" href="#what">{esc(d["cta2"])}</a>'
    head = f'<span class="eyebrow">{esc(d["eyebrow"])}</span><h1>{d["h1"]}</h1><p class="sub">{esc(d["sub"])}</p>'
    if v == 2:
        return (f'<header class="hero"><div class="wrap"><div class="hero-center">{head}'
                f'<div class="hero-cta">{cta}</div><ul class="hero-bullets" style="display:inline-grid;text-align:start">{bullets}</ul>'
                f'<div style="max-width:480px;margin:28px auto 0;text-align:start">{buy}</div>'
                f'<div class="hero-art" style="max-width:720px;margin:38px auto 0">{art}</div></div></div></header>')
    side = f'<div>{head}<ul class="hero-bullets">{bullets}</ul><div class="hero-cta">{cta}</div>{buy}</div>'
    if v == 3:
        return f'<header class="hero"><div class="wrap"><div class="hero-grid"><div class="hero-art-col">{art}</div><div class="hero-side">{side}</div></div></div></header>'
    return f'<header class="hero"><div class="wrap"><div class="hero-grid"><div class="hero-side">{side}</div><div class="hero-art-col">{art}</div></div></div></header>'

def art_block(page, lang):
    if page.get('hero_image'):
        hi = page['hero_image']
        if hi.get('plain'):
            w = f' style="max-width:{hi["w"]}px"' if hi.get('w') else ''
            return (f'<div class="hero-art"><img class="hero-img" src="{PATH}/assets/img/{hi["f"]}" '
                    f'alt="{esc(hi["alt_" + lang])}" loading="eager"{w}>'
                    f'<div class="hero-note">{esc(hi["note_" + lang])}</div></div>')
        return (f'<div class="hero-art"><div class="phone-frame"><img src="{PATH}/assets/img/{hi["f"]}" '
                f'alt="{esc(hi["alt_" + lang])}"></div>'
                f'<div class="hero-note">{esc(hi["note_" + lang])}</div></div>')
    svg = art_svg(page['slug'], page['accent'], page['accent2'], page.get('art', 'blob'))
    return f'<div class="hero-art"><div class="art">{svg}</div></div>'

MEDIA_SLOTS = {'product': (1200, 900, 3), 'service': (1200, 800, 3)}

def sec_media(page, lang):
    """Reserved image slots at exact native size, for pages with no real image yet."""
    if page.get('proof_images') or page.get('gallery'):
        return ''
    spec = MEDIA_SLOTS.get(page['kind'])
    if not spec:
        return ''
    w, h, n = spec
    if lang == 'ar':
        title = 'صور من داخل المنتج' if page['kind'] == 'product' else 'أمثلة من شغلنا'
        sub = 'كل صورة لها مكانها بمقاسها الأصلي — تُضاف هنا بدون قص ولا تكبير.'
        note = f'أماكن محجوزة — <span dir="ltr">{w}×{h}</span> بكسل لكل صورة'
        lbl = 'صورة'
    else:
        title = 'Inside the product' if page['kind'] == 'product' else 'Examples of our work'
        sub = 'Every image has a reserved slot at its exact size — added here uncropped and unscaled.'
        note = f'Reserved slots — <span dir="ltr">{w} × {h}</span> px each'
        lbl = 'Image'
    cells = ''.join(
        f'<figure class="media-slot" data-media-slot="{page["slug"]}-{i+1}" data-w="{w}" data-h="{h}" style="aspect-ratio:{w}/{h}">'
        f'<span class="slot-dim" dir="ltr">{w} × {h}</span><span class="slot-lbl">{lbl} {i+1}</span></figure>'
        for i in range(n))
    return (f'<section id="media"><div class="wrap"><div class="sec-head"><h2>{esc(title)}</h2><p>{esc(sub)}</p></div>'
            f'<div class="media-slots">{cells}</div>'
            f'<p class="media-note">{note}</p></div></section>')

ORDER = {
    1: ['intro', 'gallery', 'media', 'code', 'features', 'stats', 'inside', 'proof', 'quote', 'packages', 'forwhom', 'steps', 'faq', 'related', 'final'],
    2: ['intro', 'media', 'code', 'inside', 'stats', 'features', 'proof', 'quote', 'steps', 'packages', 'forwhom', 'faq', 'related', 'final'],
    3: ['features', 'intro', 'media', 'code', 'stats', 'proof', 'quote', 'packages', 'steps', 'inside', 'forwhom', 'faq', 'related', 'final'],
}
FUNCS = {'intro': sec_intro, 'features': sec_features, 'inside': sec_inside, 'forwhom': sec_forwhom,
         'steps': sec_steps, 'faq': sec_faq, 'stats': sec_stats, 'quote': sec_quote,
         'proof': sec_proof, 'gallery': sec_gallery, 'media': sec_media, 'final': sec_final,
         'packages': sec_packages, 'code': sec_code}

COPY_SCRIPT = r'''<script>
document.querySelectorAll('.copy-btn').forEach(function(b){b.addEventListener('click',function(){
  var t=b.getAttribute('data-code'),o=b.textContent;
  (navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){b.textContent='\u062a\u0645 \u0627\u0644\u0646\u0633\u062e \u2713';setTimeout(function(){b.textContent=o},1800)}).catch(function(){
    var i=document.createElement('input');i.value=t;document.body.appendChild(i);i.select();try{document.execCommand('copy')}catch(e){}document.body.removeChild(i);
    b.textContent='\u062a\u0645 \u0627\u0644\u0646\u0633\u062e \u2713';setTimeout(function(){b.textContent=o},1800)});
})});
</script>
'''

def render(page, lang, pages):
    d = page[lang]
    other = 'en' if lang == 'ar' else 'ar'
    dirn = 'rtl' if lang == 'ar' else 'ltr'
    canon = BASE + page['path'] + ('' if lang == 'ar' else 'en/')
    alt_ar = BASE + page['path']
    alt_en = BASE + page['path'] + 'en/'
    body = [hero(page, lang)]
    for key in ORDER[page['hero_variant']]:
        if key == 'related':
            body.append(sec_related(page, lang, pages))
        else:
            body.append(FUNCS[key](page, lang))
    body = ''.join(body)

    # language switch
    if page['langs'] == ['ar']:
        lang_switch = '<span class="lang-switch"><a class="on" href="#">عربي</a></span>'
    else:
        ar_on = 'on' if lang == 'ar' else ''
        en_on = 'on' if lang == 'en' else ''
        lang_switch = (f'<span class="lang-switch"><a class="{ar_on}" href="{PATH}{page["path"]}">عربي</a>'
                       f'<a class="{en_on}" href="{PATH}{page["path"]}en/">EN</a></span>')

    item = CAT['items'].get(page.get('price_key', ''), {})
    ld_offers = ''
    if price_ready(item):
        _cur = 'SAR' if lang == 'ar' else 'USD'
        _pr = item['sar'] if lang == 'ar' else item['usd']
        ld_offers = (f',"offers":{{"@type":"Offer","price":"{_pr}","priceCurrency":"{_cur}",'
                     f'"availability":"https://schema.org/InStock","url":"{canon}"}}')
    ld = (f'{{"@context":"https://schema.org","@type":"Product","name":{json.dumps(d["h1"].replace(chr(10)," "),ensure_ascii=False)},'
          f'"description":{json.dumps(d["meta_desc"],ensure_ascii=False)},'
          f'"brand":{{"@type":"Organization","name":"SeoCraft"}},"url":"{canon}"{ld_offers}}}')
    ld_faq = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in d['faq']]},
        ensure_ascii=False)

    if page['kind'] == 'offer':
        buybar_html = ''
    else:
        _it = CAT['items'].get(page.get('price_key', ''), {})
        _btn = buy_button(page, lang, _it, 'btn btn-pay')
        buybar_html = f'<div class="buybar"><div class="p">{price_html(lang, _it, approx=False)}</div>{_btn}</div>'

    copy_script = COPY_SCRIPT
    return f'''<!doctype html>
<html lang="{lang}" dir="{dirn}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(d["meta_title"])}</title>
<meta name="description" content="{esc(d["meta_desc"])}">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="ar" href="{alt_ar}">
{f'<link rel="alternate" hreflang="en" href="{alt_en}">' + f'<link rel="alternate" hreflang="x-default" href="{alt_ar}">' if page['langs'] != ['ar'] else ''}
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(d["meta_title"])}">
<meta property="og:description" content="{esc(d["meta_desc"])}">
<meta property="og:url" content="{canon}">
<meta property="og:locale" content="{'ar_SA' if lang=='ar' else 'en_US'}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800;900&family=Inter:wght@400;600;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{PATH}/assets/css/site.css">
<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 32 32%22><rect width=%2232%22 height=%2232%22 rx=%228%22 fill=%22{page['accent'].replace('#','%23')}%22/><text x=%2216%22 y=%2222%22 font-size=%2216%22 text-anchor=%22middle%22 fill=%22white%22 font-family=%22sans-serif%22>S</text></svg>">
<script type="application/ld+json">{ld}</script>
<script type="application/ld+json">{ld_faq}</script>
</head>
<body style="--accent:{page['accent']};--accent-2:{page['accent2']};--tint:{page['tint']}">
<header class="site-head"><div class="wrap">
  <a class="brand" href="{PATH}/"><span class="brand-mark">S</span><span>SeoCraft<span class="brand-sub"><span style="opacity:.45"> · </span>{esc((SERVICE_SUBS.get(page["slug"]) or ("", ""))[0 if lang == "ar" else 1] or d["brand_sub"])}</span></span></a>
  <nav class="head-nav">
    <a class="hide-sm" href="{PATH}/">{esc(d["nav_all"])}</a>
    <a class="hide-sm" href="#what">{esc(d["nav_what"])}</a>
    <a class="hide-sm" href="#faq">FAQ</a>
    {lang_switch}
  </nav>
</div></header>
{body}
{buybar_html}
<footer class="site-foot"><div class="wrap"><div class="foot-grid">
  <div><div class="foot-brand">SeoCraft</div><div style="margin-top:8px;max-width:38ch">{esc(d["foot_line"])}</div></div>
  <div class="foot-links"><a href="{PATH}/">{esc(d["nav_all"])}</a><a href="mailto:{CAT['business']}">{CAT['business']}</a></div>
</div>
<div style="margin-top:22px;font-size:12.5px;opacity:.65">{esc(d["foot_legal"])}</div>
</div></footer>
{copy_script}
</body></html>'''

# ---------------------------------------------------------------- hub
def render_hub(pages):
    cards = []
    for slug, p in pages.items():
        if p['kind'] == 'offer':
            continue
        ar = p['ar']; en = p['en']
        svg = art_svg(slug, p['accent'], p['accent2'], p.get('art', 'blob'))
        links = f'<a href="{PATH}{p["path"]}">عربي</a><a href="{PATH}{p["path"]}en/">English</a>'
        _it = CAT['items'].get(p.get('price_key', ''), {})
        price = money('ar', _it) if price_ready(_it) else ''
        cards.append(f'''<article class="hub-card" data-group="{p["kind"]}">
  <div class="thumb">{svg}</div>
  <span class="k">{esc(ar["kind_label"])}{' · ' + esc(price) if price else ''}</span>
  <h3>{esc(ar["card_title"])}</h3>
  <p>{esc(ar["card_desc"])}</p>
  <div class="links">{links}</div>
</article>''')
    offers = []
    for slug, p in pages.items():
        if p['kind'] != 'offer':
            continue
        svg = art_svg(slug, p['accent'], p['accent2'], p.get('art', 'blob'))
        offers.append(f'''<article class="hub-card" data-group="offer">
  <div class="thumb">{svg}</div>
  <span class="k">{esc(p["ar"]["kind_label"])}</span>
  <h3>{esc(p["ar"]["card_title"])}</h3>
  <p>{esc(p["ar"]["card_desc"])}</p>
  <div class="links"><a href="{PATH}{p["path"]}">عربي</a></div>
</article>''')
    return f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>صفحات البيع — منتجات وخدمات سيو كرافت</title>
<meta name="description" content="كل صفحات البيع في مكان واحد: منتجات رقمية جاهزة، وخدمات سيو وتطوير وبرمجة وهوية — عربي وإنجليزي.">
<link rel="canonical" href="{BASE}/">
<link href="https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800;900&family=Inter:wght@400;600;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{PATH}/assets/css/site.css">
</head>
<body style="--accent:#1f6feb;--accent-2:#7c3aed;--tint:#eef4ff">
<header class="site-head"><div class="wrap">
  <a class="brand" href="{PATH}/"><span class="brand-mark">S</span><span>SeoCraft</span></a>
  <nav class="head-nav"><a class="hide-sm" href="#products">المنتجات</a><a class="hide-sm" href="#services">الخدمات</a><a class="hide-sm" href="#offers">عروض</a>
  <a class="hide-sm" href="mailto:{CAT['business']}">{CAT['business']}</a></nav>
</div></header>
<header class="hub-hero"><div class="wrap">
  <span class="eyebrow">كل شيء في مكان واحد</span>
  <h1 style="font-size:clamp(30px,4.4vw,50px)">صفحات بيع <span class="hl">جاهزة</span> لكل منتج وخدمة</h1>
  <p class="sub">منتجات رقمية بملفات جاهزة، وخدمات تُنفَّذ بخطوات واضحة. كل صفحة مستقلة بنصها وبنيتها، وبنسختين عربي وإنجليزي — إلا عرضي اليوم الوطني فبالعربي فقط.</p>
</div></header>
<section id="products" style="padding-top:36px"><div class="wrap">
  <div class="sec-head"><h2>المنتجات</h2><p>منتجات رقمية بوصول مدى الحياة.</p></div>
  <div class="hub-grid">{''.join(cards[:8])}</div>
</div></section>
<section id="services" class="sec-surface"><div class="wrap">
  <div class="sec-head"><h2>الخدمات</h2><p>خدمات تُنفَّذ على مراحل واضحة، وبأسعار تُثبَّت قبل البدء.</p></div>
  <div class="hub-grid">{''.join(cards[8:])}</div>
</div></section>
<section id="offers"><div class="wrap">
  <div class="sec-head"><h2>عروض اليوم الوطني</h2><p>صفحتان عربيتان لعرض منتجات نون ونمشي مع كود خصم YES999.</p></div>
  <div class="hub-grid">{''.join(offers)}</div>
</div></section>
<section class="sec-tight"><div class="wrap"><div class="final">
  <h2>عندك سؤال قبل الشراء؟</h2>
  <p>راسلنا على {CAT['business']} ونرد عليك بالتفاصيل والسعر النهائي قبل الدفع.</p>
  <div class="hero-cta"><a class="btn btn-primary" href="mailto:{CAT['business']}">راسلنا</a></div>
</div></div></section>
<footer class="site-foot"><div class="wrap"><div class="foot-grid">
  <div><div class="foot-brand">SeoCraft</div><div style="margin-top:8px">صفحات البيع الرسمية للمنتجات والخدمات.</div></div>
  <div class="foot-links"><a href="mailto:{CAT['business']}">{CAT['business']}</a></div>
</div></div></footer>
</body></html>'''

# ---------------------------------------------------------------- write
def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(content)

def main():
    validate_prices()
    pages = load_pages()
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    # assets
    shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(OUT, 'assets'))
    for slug, p in pages.items():
        p['slug'] = slug
        p['path'] = f'/o/{slug}/' if p['kind'] == 'offer' else f'/p/{slug}/'
    for slug, p in pages.items():
        if p['kind'] == 'offer':
            write(f'o/{slug}/index.html', render(p, 'ar', pages))
        else:
            write(f'p/{slug}/index.html', render(p, 'ar', pages))
            write(f'p/{slug}/en/index.html', render(p, 'en', pages))
    write('index.html', render_hub(pages))
    write('thank-you/index.html', open(os.path.join(ROOT, 'thank-you.html'), encoding='utf-8').read())
    write('404.html', open(os.path.join(ROOT, '404.html'), encoding='utf-8').read())
    # thank-you is a post-form page, not a page a reader starts from: kept out of the sitemap
    urls = [f'{BASE}/']
    for slug, p in pages.items():
        urls.append(BASE + p['path'])
        if p['kind'] != 'offer':
            urls.append(BASE + p['path'] + 'en/')
    sm = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + ''.join(f'<url><loc>{u}</loc></url>\n' for u in urls) + '</urlset>\n')
    write('sitemap.xml', sm)
    write('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n')
    print(f'built {len(pages)} pages -> {OUT}')

if __name__ == '__main__':
    main()
