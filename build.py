#!/usr/bin/env python3
"""Builds the public site: the home and support pages from `src/`, the legal pages from the app's `legal/`.

The legal text's source of truth is the app repository's `legal/` folder, which the app also shows on
screen. Run after changing `src/`, `icons/` or those files, then commit the generated HTML:

    pip install markdown
    python3 build.py ../Everyday-Gym/legal
"""
import re
import sys
from pathlib import Path
from urllib.parse import quote

import markdown

ROOT = Path(__file__).parent
SITE = "https://everydaygym.rcadev.com.br/"
EMAIL = "rcadevteam@gmail.com"
SUPPORT_EMAIL = "suporte@rcadev.com.br"
# The support form, shared with other apps and kept in its own project; `app` and `lang` are its contract.
SUPPORT_FORM = "https://suporte.rcadev.com.br/?app=everydaygym&amp;lang="
PACKAGE = "app.everydaygym"
# GoatCounter site code (https://<code>.goatcounter.com): page views without cookies or personal data.
GOATCOUNTER = "everydaygym"

# Every page and its folder per language ("" is the site root). Home and support come from
# src/<key>.<lang>.html, the legal pages from the app's legal/ folder.
PAGES = {
    "home": {"pt": "", "en": "en/"},
    "support": {"pt": "suporte/", "en": "support/"},
    "privacy": {"pt": "privacidade/", "en": "privacy/"},
    "terms": {"pt": "termos/", "en": "terms/"},
}
LEGAL = {("privacy", "pt"): "PRIVACIDADE.md", ("privacy", "en"): "PRIVACY.md",
         ("terms", "pt"): "TERMOS.md", ("terms", "en"): "TERMS.md"}

T = {
    "pt": {
        "html_lang": "pt-BR",
        "home_title": "Everyday Gym: monte, registre e acompanhe seus treinos",
        "description": "Diário de treino para academia: importe o treino de um print, registre série por série e veja "
                       "sua evolução. Grátis, sem conta, sem anúncios e sem internet: seus dados ficam no celular.",
        "support_title": "Suporte · Everyday Gym",
        "support_description": "Ajuda, perguntas comuns e contato do Everyday Gym.",
        "how": "Como funciona", "how_id": "como-funciona", "features": "Recursos", "features_id": "recursos",
        "watch": "Relógio", "watch_id": "relogio",
        "beta": "Entrar no beta", "support": "Suporte", "privacy_short": "Privacidade",
        "privacy": "Política de privacidade", "terms": "Termos de uso", "lang_group": "Idioma",
        "mail_subject": "Quero entrar no beta do Everyday Gym",
        "mail_body": "Olá! Quero participar do teste fechado do Everyday Gym.\n\n"
                     "E-mail da minha conta Google (o mesmo da Play Store): \n"
                     "Modelo do celular: \n",
        "support_subject": "Suporte do Everyday Gym",
        "og": "assets/og-pt.jpg",
    },
    "en": {
        "html_lang": "en-US",
        "home_title": "Everyday Gym: plan, log and track your gym workouts",
        "description": "A gym workout tracker: import your plan from a screenshot, log set by set and see your progress. "
                       "Free, with no account, no ads and no internet: your data stays on your phone.",
        "support_title": "Support · Everyday Gym",
        "support_description": "Help, common questions and contact for Everyday Gym.",
        "how": "How it works", "how_id": "how", "features": "Features", "features_id": "features",
        "watch": "Watch", "watch_id": "watch",
        "beta": "Join the beta", "support": "Support", "privacy_short": "Privacy",
        "privacy": "Privacy policy", "terms": "Terms of use", "lang_group": "Language",
        "mail_subject": "I want to join the Everyday Gym beta",
        "mail_body": "Hi! I would like to join the Everyday Gym closed test.\n\n"
                     "My Google account email (the one I use on the Play Store): \n"
                     "Phone model: \n",
        "support_subject": "Everyday Gym support",
        "og": "assets/og-en.jpg",
    },
}

FLAGS = {
    "pt": ("Português (Brasil)", '<svg viewBox="0 0 20 14"><rect width="20" height="14" fill="#009c3b"/>'
           '<path d="M10 1.8 18 7 10 12.2 2 7z" fill="#ffdf00"/><circle cx="10" cy="7" r="3.2" fill="#002776"/></svg>'),
    "en": ("English (US)", '<svg viewBox="0 0 19 10" preserveAspectRatio="none"><rect width="19" height="10" fill="#b22234"/>'
           '<path d="M0 1.15h19M0 2.69h19M0 4.23h19M0 5.77h19M0 7.31h19M0 8.85h19" stroke="#fff" stroke-width=".77"/>'
           '<rect width="7.6" height="5.38" fill="#3c3b6e"/></svg>'),
}

TEMPLATE = """<!DOCTYPE html>
<html lang="{html_lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{description}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{description}">
  <meta property="og:image" content="{site}{og}">
  <meta name="theme-color" content="#000000">
{alternates}
  <link rel="icon" href="{root}favicon.png">
  <link rel="stylesheet" href="{root}assets/site.css">
{redirect}  <script data-goatcounter="https://{goatcounter}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head>
<body>
<header class="top">
  <div class="wrap">
    <a class="brand" href="{home}"><img src="{root}assets/icon.png" alt="">Everyday Gym</a>
    <nav>
{nav}
      <div class="lang" role="group" aria-label="{lang_group}">
{flags}
      </div>
    </nav>
  </div>
</header>

{main}

<footer class="bottom">
  <div class="wrap">
    <span>© 2026 RCA Dev · <a href="mailto:{email}">{email}</a></span>
    <nav>
      <a href="{privacy_href}">{privacy}</a>
      <a href="{terms_href}">{terms}</a>
      <a href="{support_href}">{support}</a>
    </nav>
  </div>
</footer>
<script src="{root}assets/site.js"></script>
</body>
</html>
"""

# On the Portuguese home only: English for whoever picked it, or whose browser is in another language
# (the choice made with the flags wins).
REDIRECT = """  <script>
    try { const s = localStorage.getItem("everydaygym-lang"); if (s === "en" || (!s && !/^pt/i.test(navigator.language))) location.replace("en/" + location.hash); } catch (e) {}
  </script>
"""


OPT, CURRENT_PAGE, CURRENT_LANG = ' class="opt"', ' aria-current="page"', ' aria-current="true"'


def icon(name: str) -> str:
    """A Tabler outline icon from icons/, inlined so the pages need no script for it."""
    svg = (ROOT / "icons" / f"{name}.svg").read_text(encoding="utf-8")
    paths = "".join(p for p in re.findall(r"<path[^>]*/>", svg) if 'd="M0 0h24v24H0z"' not in p)
    return ('<span class="ic"><svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{paths}</svg></span>')


def mailto(subject: str, body: str = "", email: str = EMAIL) -> str:
    """A mailto link, to the developer by default, escaped for an HTML attribute."""
    query = "subject=" + quote(subject) + ("&amp;body=" + quote(body) if body else "")
    return f"mailto:{email}?{query}"


def web_links(text: str) -> str:
    """Adapts links written for the app (which shows them as plain text) to the web."""
    for (key, lang), source in LEGAL.items():
        text = text.replace(f"]({source})", f"](../{PAGES[key][lang]})")
    text = re.sub(r"\((policies\.google\.com/privacy)\)", r"([\1](https://\1))", text)
    text = re.sub(r"([\w.+-]+@[\w-]+(?:\.\w+)+)", r"[\1](mailto:\1)", text)
    # The app's renderer accepts a list right after a paragraph; Python-Markdown needs a blank line.
    return re.sub(r"(?m)^(?!- )(.+)\n(?=- )", "\\1\n\n", text)


def render(key: str, lang: str, legal: Path) -> str:
    t = T[lang]
    root = "../" * PAGES[key][lang].count("/")

    def href(page: str, page_lang: str = lang) -> str:
        return (root + PAGES[page][page_lang]) or "./"

    home = href("home")
    if key in ("home", "support"):
        body = (ROOT / "src" / f"{key}.{lang}.html").read_text(encoding="utf-8")
        title = t[f"{key}_title"] if key == "support" else t["home_title"]
        description = t["support_description"] if key == "support" else t["description"]
    else:
        text = web_links((legal / LEGAL[(key, lang)]).read_text(encoding="utf-8"))
        title = text.splitlines()[0].lstrip("# ").strip()
        description = title
        body = ('<main class="doc">\n  <div class="wrap">\n'
                + markdown.markdown(text, extensions=["tables"]) + "\n  </div>\n</main>")

    values = {
        "beta_mailto": mailto(t["mail_subject"], t["mail_body"]),
        "support_mailto": mailto(t["support_subject"], email=SUPPORT_EMAIL),
        "support_email": SUPPORT_EMAIL, "support_form": SUPPORT_FORM + lang,
        "email": EMAIL,
        "play_testing": f"https://play.google.com/apps/testing/{PACKAGE}",
        "play_store": f"https://play.google.com/store/apps/details?id={PACKAGE}",
        "home": home, "root": root,
        "privacy_href": href("privacy"), "terms_href": href("terms"), "support_href": href("support"),
    }
    body = re.sub(r"\{icon:([\w-]+)\}", lambda m: icon(m.group(1)), body)
    body = re.sub(r"\{(\w+)\}", lambda m: values.get(m.group(1), m.group(0)), body)

    if key == "home":
        nav = [("opt", f"#{t['how_id']}", t["how"]), ("opt", f"#{t['watch_id']}", t["watch"]),
               ("opt", f"#{t['features_id']}", t["features"]),
               ("", "#beta", t["beta"]), ("opt", href("support"), t["support"])]
    else:
        nav = [("", f"{home}#beta", t["beta"]), ("opt", href("privacy"), t["privacy_short"]),
               ("", href("support"), t["support"])]
    nav_html = "\n".join(
        f'      <a{OPT if cls else ""} href="{h}"{CURRENT_PAGE if h == href(key) else ""}>{label}</a>'
        for cls, h, label in nav)
    flags = "\n".join(
        f'        <a href="{href(key, fl)}" hreflang="{T[fl]["html_lang"]}"{CURRENT_LANG if fl == lang else ""}'
        f' title="{FLAGS[fl][0]}" aria-label="{FLAGS[fl][0]}">{FLAGS[fl][1]}</a>'
        for fl in ("pt", "en"))
    alternates = "\n".join(
        f'  <link rel="alternate" hreflang="{T[fl]["html_lang"]}" href="{SITE}{PAGES[key][fl]}">' for fl in ("pt", "en"))
    alternates += f'\n  <link rel="alternate" hreflang="x-default" href="{SITE}{PAGES[key]["en"]}">'

    return TEMPLATE.format(
        html_lang=t["html_lang"], goatcounter=GOATCOUNTER, title=title, description=description, site=SITE, og=t["og"],
        alternates=alternates, root=root, redirect=REDIRECT if (key, lang) == ("home", "pt") else "",
        home=home, nav=nav_html, lang_group=t["lang_group"], flags=flags, main=body.strip(), email=EMAIL,
        privacy_href=href("privacy"), privacy=t["privacy"], terms_href=href("terms"), terms=t["terms"],
        support_href=href("support"), support=t["support"],
    )


def main(legal: Path) -> None:
    for key, folders in PAGES.items():
        for lang, folder in folders.items():
            out = ROOT / folder / "index.html"
            out.parent.mkdir(exist_ok=True)
            out.write_text(render(key, lang, legal), encoding="utf-8")
            print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "../Everyday-Gym/legal"))
