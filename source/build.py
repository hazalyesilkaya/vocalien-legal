"""Builds the site from source/content. Run: pip install markdown && python3 source/build.py"""
import re
import unicodedata
from pathlib import Path
from xml.sax.saxutils import escape

import markdown

HERE = Path(__file__).parent
ROOT = HERE.parent
SITE = "https://hazalyesilkaya.github.io/vocalien-legal/"

# Change the date whenever a text changes.
DATE = {"en": "29 December 2026", "tr": "29 Aralık 2026"}
NAME = "Hazal Yeşilkaya"
EMAIL = "yesilkayahazal@gmail.com"
PLACE = "Konak, İzmir, Türkiye"

PAGES = ["privacy", "terms", "ads"]
UI = {
    "en": {
        "privacy": "Privacy policy", "terms": "Terms of use", "ads": "Ads and Vocalien Plus",
        "privacy_short": "Privacy", "terms_short": "Terms", "ads_short": "Ads and Plus",
        "privacy_about": "Your videos stay on your phone. What the app keeps, and which data Google’s ads use.",
        "terms_about": "What you can do with the app, who owns your clips and what is not allowed.",
        "ads_about": "When ads appear, how crowned voices open, and how to cancel a subscription.",
        "date": "Effective", "contents": "On this page", "short": "In short", "skip": "Skip to content",
        "home": "Vocalien home", "other": "Türkçe", "headline": "Try on another voice",
        "intro": "Vocalien is an Android app that changes the voices in your videos and sound recordings, right on your phone.",
        "documents": "Privacy, terms and ads", "contact": "Contact",
        "contact_text": "Questions, privacy requests or a problem with the app? Write to us.",
        "description": "Privacy policy, terms of use and information about ads and subscriptions for the Android app Vocalien.",
    },
    "tr": {
        "privacy": "Gizlilik politikası", "terms": "Kullanım koşulları", "ads": "Reklamlar ve Vocalien Plus",
        "privacy_short": "Gizlilik", "terms_short": "Koşullar", "ads_short": "Reklam ve Plus",
        "privacy_about": "Videoların telefonunda kalır. Uygulamanın neleri sakladığı ve Google reklamlarının hangi verileri kullandığı.",
        "terms_about": "Uygulamayla neler yapabileceğin, içeriklerin kime ait olduğu ve nelerin yasak olduğu.",
        "ads_about": "Reklamların ne zaman çıktığı, taçlı seslerin nasıl açıldığı ve aboneliğin nasıl iptal edildiği.",
        "date": "Yürürlük tarihi", "contents": "Bu sayfada", "short": "Kısaca", "skip": "İçeriğe geç",
        "home": "Vocalien ana sayfa", "other": "English", "headline": "Sesin kılıktan kılığa girsin",
        "intro": "Vocalien, videolarındaki ve ses kayıtlarındaki sesleri doğrudan telefonunda değiştiren bir Android uygulamasıdır.",
        "documents": "Gizlilik, koşullar ve reklamlar", "contact": "İletişim",
        "contact_text": "Bir sorun, gizlilik talebin veya uygulamayla ilgili bir sıkıntın mı var? Bize yaz.",
        "description": "Android uygulaması Vocalien’in gizlilik politikası, kullanım koşulları, reklam ve abonelik bilgileri.",
    },
}


def slug(text, _separator="-"):
    text = re.sub(r"['’]", "", text.replace("ı", "i").replace("İ", "I"))
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def convert(lang, page):
    contact = f"**{NAME}**  \n{PLACE}  \n[{EMAIL}](mailto:{EMAIL}?subject=Vocalien)"
    text = (HERE / "content" / lang / f"{page}.md").read_text("utf-8")
    text = text.replace("{{contact}}", contact).replace("{{name}}", NAME)
    text = re.sub(r"::: short\n(.*?)\n:::", rf'<div class="short" markdown="1">\n\n**{UI[lang]["short"]}**\n\n\1\n\n</div>', text, flags=re.S)
    text = text.replace("'", "’")
    md = markdown.Markdown(extensions=["tables", "toc", "md_in_html"], extension_configs={"toc": {"slugify": slug}})
    html = md.convert(text)
    # Labels let the tables turn into stacked rows on phones.
    def label(table):
        heads = re.findall(r"<th>(.*?)</th>", table[0])
        def row(match):
            names = iter(heads)
            return re.sub(r"<td>", lambda _: f'<td data-label="{escape(next(names))}">', match[0])
        return re.sub(r"<tr>.*?</tr>", row, table[0], flags=re.S)
    html = re.sub(r"<table>.*?</table>", label, html, flags=re.S)
    toc = "".join(f'<li><a href="#{t["id"]}">{t["name"]}</a></li>' for t in md.toc_tokens)
    return html, toc


def shell(lang, page, title, body, description):
    t = UI[lang]
    up = "" if lang == "en" else "../"
    file = "" if page == "index" else f"{page}.html"
    other = f"tr/{file}" if lang == "en" else f"../{file}"
    if other == "../":
        other = "../index.html"
    if other == "tr/":
        other = "tr/index.html"
    nav = "".join(
        f'<a href="{p}.html"{" aria-current=page" if p == page else ""}>{t[p + "_short"]}</a>' for p in PAGES)
    foot = "".join(f'<a href="{p}.html">{t[p]}</a>' for p in PAGES)
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{escape(description)}">
<meta name="theme-color" content="#0F1012">
<link rel="canonical" href="{SITE}{'' if lang == 'en' else 'tr/'}{file}">
<link rel="alternate" hreflang="en" href="{SITE}{file}">
<link rel="alternate" hreflang="tr" href="{SITE}tr/{file}">
<link rel="icon" href="{up}assets/icon.png">
<link rel="stylesheet" href="{up}assets/style.css">
</head>
<body class="{page}">
<a class="skip" href="#main">{t['skip']}</a>
<header>
<a class="brand" href="index.html" aria-label="{t['home']}"><img src="{up}assets/wordmark.webp" width="754" height="157" alt="Vocalien"></a>
<nav>{nav}</nav>
<a class="lang" href="{other}" lang="{'tr' if lang == 'en' else 'en'}">{t['other']}</a>
</header>
{body}
<footer>
<div>{foot}</div>
<p>© 2026 {NAME} · <a href="mailto:{EMAIL}?subject=Vocalien">{EMAIL}</a></p>
</footer>
</body>
</html>
"""


def document(lang, page):
    t = UI[lang]
    html, toc = convert(lang, page)
    body = f"""<main id="main">
<div class="title"><h1>{t[page]}</h1><p>{t['date']}: {DATE[lang]}</p></div>
<div class="columns">
<details class="toc"><summary>{t['contents']}</summary><ol>{toc}</ol></details>
<article>
{html}
</article>
</div>
</main>"""
    return shell(lang, page, f"Vocalien: {t[page]}", body, t[page + "_about"])


def home(lang):
    t = UI[lang]
    up = "" if lang == "en" else "../"
    bars = "".join(f'<i style="--h:{h}">{icon}</i>' for h, icon in zip((27, 52, 79, 100, 79, 52, 27), icons(up)))
    cards = "".join(
        f'<li><a href="{p}.html"><strong>{t[p]}</strong><span>{t[p + "_about"]}</span></a></li>' for p in PAGES)
    body = f"""<main id="main">
<section class="hero"><div><h1>{t['headline']}</h1><p>{t['intro']}</p></div><div class="bars" aria-hidden="true">{bars}</div></section>
<section class="documents"><h2>{t['documents']}</h2><ul>{cards}</ul></section>
<section class="contact"><h2>{t['contact']}</h2><p>{t['contact_text']}</p><p><a href="mailto:{EMAIL}?subject=Vocalien">{EMAIL}</a></p></section>
</main>"""
    return shell(lang, "index", "Vocalien", body, t["description"])


def icons(up):
    for name in ("duck", "kids", "robot", None, "lion", "witch", "ghost"):
        yield (HERE / "icons" / f"{name}.svg").read_text() if name else f'<img src="{up}assets/mark.webp" alt="">'


for lang in UI:
    target = ROOT if lang == "en" else ROOT / lang
    target.mkdir(exist_ok=True)
    (target / "index.html").write_text(home(lang), "utf-8")
    for page in PAGES:
        (target / f"{page}.html").write_text(document(lang, page), "utf-8")
