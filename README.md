# Everyday Gym: public site

Public site of the Everyday Gym Android app, served by GitHub Pages from `main`:
https://everydaygym.rcadev.com.br/. The Play Store listing links to the privacy policy here.

| Page | Portuguese | English |
|---|---|---|
| Home: what it is, how it works, the watch app, features, screens, joining the beta, FAQ | `/` | `en/` |
| Support | `suporte/` | `support/` |
| Privacy policy (Play Store URL: `privacy/`) | `privacidade/` | `privacy/` |
| Terms of use | `termos/` | `terms/` |

The app is in closed testing, so the download is through Google Play: visitors email
rcadevteam@gmail.com with their Google account to be added to the testers, then join through the
testing page (`play.google.com/apps/testing/app.everydaygym`) and install from the Play Store.

## Support
The support page sends people to the form at https://suporte.rcadev.com.br/ (`SUPPORT_FORM` in `build.py`), with
suporte@rcadev.com.br as the alternative. Beta requests still go to rcadevteam@gmail.com. What the form receives is
described in section 7 of the privacy policy (version 2).

## Domain
`everydaygym.rcadev.com.br` is a subdomain of `rcadev.com.br` (Registro.br, DNS on Cloudflare's free plan; other
subdomains belong to other projects). GitHub Pages still hosts the site:
- Cloudflare › `rcadev.com.br` › DNS: `CNAME`, name `everydaygym`, target `castancarvalho.github.io`, proxy status
  **DNS only** (gray cloud: GitHub issues the HTTPS certificate and must see the record itself).
- This repository › Settings › Pages: custom domain `everydaygym.rcadev.com.br`, **Enforce HTTPS** on. GitHub keeps it
  in the `CNAME` file of `main`: never delete that file.

The old address, `https://castancarvalho.github.io/everydaygym/`, redirects to the new one page by page while the custom
domain is set, so old links (the Play Store listing, shared links) keep working. The address is written in one place,
`SITE` in `build.py`.

## Building
Never edit the generated `index.html` files by hand. `build.py` writes every page from one template
(header, language flags, footer):
- home and support from `src/<page>.<pt|en>.html` (`{icon:<name>}` inlines `icons/<name>.svg`; `{root}`,
  `{home}`, `{email}`, `{beta_mailto}`, `{support_form}`, `{play_store}` and the like are filled in);
- privacy and terms from the app repository's `legal/` folder, which the app also shows on screen, so
  the page and the app always say the same thing.

```bash
pip install markdown
python3 build.py ../Everyday-Gym/legal
```

When you change a page's text in one language, change the other too. The Portuguese home sends
visitors whose browser is in another language to `en/` until they pick a flag (`assets/site.js`
remembers it).

## Page views
[GoatCounter](https://www.goatcounter.com), site code `everydaygym` (`GOATCOUNTER` in `build.py`;
dashboard at https://everydaygym.goatcounter.com): no cookies, no personal data. Clicks on the beta email,
testing page, Play Store and support form buttons are counted as events `beta-email`, `beta-testing-page`, `play-store` and
`support-form`.

## Assets
- `assets/site.css`: the app's dark green palette (`Color.kt`, GreenDark) with One UI pills and cards.
- `assets/screens/<pt|en>/1–8.webp`, `assets/hero-<pt|en>.webp` and `assets/og-<pt|en>.jpg` are the dark version of the
  Play Store images. Never edit them: the app repository writes them here, after its StoreScreenshot tests, with
  `node tools/store_screenshots/frame.cjs --site ../everydaygym` and the same option of `graphics.cjs`.
  The eight screens are one scene cut in eight, so keep their order.
- `assets/icon.png` and `favicon.png` come from the listing's icon (`androidApp/src/main/play/listings/`).
- `assets/watch/<pt|en>/1–5.webp`: the listing's `graphics/wear-screenshots/`, lossless WebP; the watch case around them is
  drawn in `site.css` (`.watch`). When the watch app is on the Play Store, take "coming soon" out of the home's watch section and FAQ.
- `icons/`: [Tabler Icons](https://tabler.io/icons) outline SVGs (MIT, `icons/LICENSE-tabler`).
