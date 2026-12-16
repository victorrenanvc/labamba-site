#!/usr/bin/env python3
"""Gera as partes de SEO do site do Labamba Studio a partir de content.json e index.html.

Roda sozinho no GitHub (Actions) sempre que content.json ou index.html mudam.
Cria/atualiza:
  - bloco de SEO no <head> do index.html (canonical, hreflang, ficha para o Google)
  - links dos cases no rodapé
  - es/index.html (versão em espanhol)
  - cases/<slug>/index.html e es/casos/<slug>/index.html (uma página por case)
  - sitemap.xml e robots.txt
"""
import html
import json
import re
import unicodedata
from datetime import date
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://labambastudio.com.br"
TODAY = date.today().isoformat()
STUDIO_EMAIL = "victor@labambastudio.com.br"
INSTAGRAM = "https://www.instagram.com/labamba.art/"

CAT_ES = {"Identidade": "Identidad", "Campanha": "Campaña", "Apresentações": "Presentaciones"}

TXT = {
    "pt": {
        "title": "Labamba Studio · Direção de criação para marcas do Brasil e da América Latina",
        "desc": "Direção de criação com cabeça de agência grande e contato direto com quem cria. Campanhas, identidade e key visual para marcas e agências do Brasil e da América Latina, em português e espanhol.",
        "ogdesc": "Estúdio de criação latino-americano para agências e marcas, por Victor Renan.",
        "home": "/",
        "cases_dir": "cases",
        "challenge": "Desafio", "solution": "Solução", "scope": "Entregas",
        "back": "← Todos os cases", "cta_t": "Quer um projeto assim?",
        "cta_p": "Conte o desafio, o prazo e onde a peça vai rodar. Eu respondo com uma proposta sob medida, sem compromisso.",
        "cta_b": "Pedir uma proposta ↗",
        "wa": "Olá Victor! Vi o case {c} no site da Labamba e quero pedir uma proposta. O projeto é: ",
        "case_desc": "Case {cli} · {tit} ({cat}), por Labamba Studio, estúdio de criação e direção de arte em Goiânia. {d}",
        "foot": "Cases",
        "other": "ES", "other_label": "Ver em espanhol",
        "locale": "pt_BR", "lang": "pt-BR",
        "job": "Diretor de arte e coordenador de criação",
    },
    "es": {
        "title": "Labamba Studio · Dirección creativa para marcas de Brasil y América Latina",
        "desc": "Dirección creativa con cabeza de agencia grande y contacto directo con quien crea. Campañas, identidad visual y key visual para marcas y agencias de Brasil y América Latina, en español y portugués.",
        "ogdesc": "Estudio creativo latinoamericano para agencias y marcas, por Victor Renan.",
        "home": "/es/",
        "cases_dir": "es/casos",
        "challenge": "Desafío", "solution": "Solución", "scope": "Entregables",
        "back": "← Todos los casos", "cta_t": "¿Quieres un proyecto así?",
        "cta_p": "Cuéntame el desafío, el plazo y dónde va a circular la pieza. Te respondo con una propuesta a medida, sin compromiso.",
        "cta_b": "Pedir una propuesta ↗",
        "wa": "¡Hola Victor! Vi el caso {c} en el sitio de Labamba y quiero pedir una propuesta. El proyecto es: ",
        "case_desc": "Caso {cli} · {tit} ({cat}), por Labamba Studio, estudio de creación y dirección de arte en Brasil. {d}",
        "foot": "Casos",
        "other": "PT", "other_label": "Ver em português",
        "locale": "es_LA", "lang": "es",
        "job": "Director de arte y coordinador creativo",
    },
}


def esc(s):
    return html.escape(str(s or ""), quote=True)


def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def img_url(p):
    return SITE + quote(p)


def case_slug(c, lang):
    return slugify(f"{c['cliente']} {c['titulo_' + lang] or c['titulo_pt']}")


def case_path(c, lang):
    return f"/{TXT[lang]['cases_dir']}/{case_slug(c, lang)}/"


def cat(c, lang):
    return CAT_ES.get(c["categoria"], c["categoria"]) if lang == "es" else c["categoria"]


def real(s):
    """Ignora textos de exemplo do painel, como "[Qual era o problema...]"."""
    s = (s or "").strip()
    return "" if s.startswith("[") else s


def clip(s, n=155):
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= n else s[: n - 1].rsplit(" ", 1)[0] + "…"


def org_jsonld(data, lang):
    contato = data["contato"]
    services = [s["nome_" + lang] or s["nome_pt"] for s in data["servicos"]]
    t = TXT[lang]
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "ProfessionalService",
                "@id": SITE + "/#studio",
                "name": "Labamba Studio",
                "url": SITE + t["home"],
                "image": SITE + "/img/og.jpg",
                "description": t["desc"],
                "email": STUDIO_EMAIL,
                "telephone": "+" + re.sub(r"\D", "", contato["whatsapp"]),
                "priceRange": "$$",
                "address": {"@type": "PostalAddress", "addressLocality": "Goiânia",
                            "addressRegion": "GO", "addressCountry": "BR"},
                "areaServed": ["Brasil", "América Latina", "Paraguay", "Argentina", "Uruguay",
                               "Chile", "Bolivia", "Perú", "Colombia", "México", "Portugal", "España"],
                "knowsLanguage": ["pt-BR", "es"],
                "founder": {"@id": SITE + "/#victor"},
                "sameAs": [contato["linkedin"], INSTAGRAM],
                "hasOfferCatalog": {
                    "@type": "OfferCatalog",
                    "name": "Serviços" if lang == "pt" else "Servicios",
                    "itemListElement": [{"@type": "Offer", "itemOffered": {"@type": "Service", "name": s}}
                                        for s in services],
                },
            },
            {
                "@type": "Person",
                "@id": SITE + "/#victor",
                "name": "Victor Renan",
                "alternateName": "Labamba",
                "jobTitle": t["job"],
                "image": SITE + "/img/victor.jpg",
                "worksFor": {"@id": SITE + "/#studio"},
                "sameAs": [contato["linkedin"], INSTAGRAM],
            },
            {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "Labamba Studio",
             "inLanguage": ["pt-BR", "es"]},
        ],
    }


def head_block(data, lang):
    t = TXT[lang]
    url = SITE + t["home"]
    return "\n".join([
        "<!--seo:start (gerado por tools/gerar_seo.py; não editar à mão)-->",
        f'<link rel="canonical" href="{url}">',
        f'<link rel="alternate" hreflang="pt-BR" href="{SITE}/">',
        f'<link rel="alternate" hreflang="es" href="{SITE}/es/">',
        f'<link rel="alternate" hreflang="x-default" href="{SITE}/">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:locale" content="{t["locale"]}">',
        '<meta property="og:site_name" content="Labamba Studio">',
        '<meta name="robots" content="index, follow, max-image-preview:large">',
        '<script type="application/ld+json">' + json.dumps(org_jsonld(data, lang), ensure_ascii=False) + "</script>",
        "<!--seo:end-->",
    ])


def footer_links(data, lang):
    t = TXT[lang]
    links = " ".join(f'<a href="{case_path(c, lang)}">{esc(c["cliente"])} · {esc(c["titulo_" + lang] or c["titulo_pt"])}</a>'
                     for c in data["cases"])
    return (f'<!--cases:start--><nav class="mono muted" aria-label="{t["foot"]}" '
            f'style="flex-basis:100%;display:flex;flex-wrap:wrap;gap:8px 18px;font-size:12px">'
            f'<span>{t["foot"]}:</span> {links}</nav><!--cases:end-->')


def replace_block(src, start, end, new, anchor_after=None):
    pat = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if pat.search(src):
        return pat.sub(lambda _: new, src, count=1)
    if anchor_after and anchor_after in src:
        return src.replace(anchor_after, anchor_after + "\n" + new, 1)
    raise SystemExit(f"Não achei onde inserir {start}")


def build_index(src, data, lang):
    t = TXT[lang]
    out = src
    # caminhos que precisam funcionar também dentro de /es/
    out = out.replace('src="img/', 'src="/img/').replace("fetch('content.json'", "fetch('/content.json'")
    out = out.replace('content="/img/og.jpg"', f'content="{SITE}/img/og.jpg"')
    if "location.pathname.indexOf('/es')" not in out:
        out = out.replace("if (location.hash === '#es') initial = 'es';",
                          "if (location.pathname.indexOf('/es') === 0) initial = 'es';\n"
                          "if (location.hash === '#es') initial = 'es';", 1)
    out = replace_block(out, "<!--seo:start", "<!--seo:end-->", head_block(data, lang),
                        anchor_after=re.search(r'<meta name="description"[^>]*>', out).group(0))
    out = replace_block(out, "<!--cases:start-->", "<!--cases:end-->", footer_links(data, lang),
                        anchor_after='<span>© <span id="yr">2026</span> Labamba Studio</span>\n    </nav>')
    if lang == "es":
        out = re.sub(r'<html lang="[^"]*"', '<html lang="es"', out, count=1)
        out = re.sub(r"<title>.*?</title>", f"<title>{esc(t['title'])}</title>", out, count=1, flags=re.S)
        out = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{esc(t["desc"])}">', out, count=1)
        out = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{esc(t["title"])}">', out, count=1)
        out = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{esc(t["ogdesc"])}">', out, count=1)
    return out


CASE_CSS = """
:root{--bg:#F1ECE3;--surface:#E9E3D7;--line:#D3CABA;--fg:#121212;--muted:#5F594F;--signal:#FF2E93}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font-family:'Geist',system-ui,sans-serif;font-size:17px;line-height:1.55;-webkit-font-smoothing:antialiased}
a{color:inherit}img{max-width:100%;display:block}
.wrap{max-width:1200px;margin:0 auto;padding:0 clamp(16px,4vw,48px)}
.mono{font-family:'Geist Mono',ui-monospace,monospace;font-size:13px;letter-spacing:.04em;text-transform:uppercase}
.muted{color:var(--muted)}
header{display:flex;justify-content:space-between;align-items:center;padding:22px 0;border-bottom:1px solid var(--line)}
.logo{font-weight:800;font-size:22px;letter-spacing:-.02em;text-decoration:none}
.logo i{display:inline-block;width:10px;height:10px;background:var(--signal);margin-left:4px}
header nav{display:flex;gap:18px}header nav a{text-decoration:none}
.hero{padding:clamp(40px,8vw,96px) 0 32px}
.hero h1{font-size:clamp(44px,8vw,112px);line-height:.95;letter-spacing:-.04em;font-weight:800;margin:14px 0 0}
.tag{display:inline-block;background:var(--fg);color:var(--bg);padding:6px 10px}
.cover{border-radius:4px;overflow:hidden;margin:8px 0 48px}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:32px;padding:32px 0;border-top:1px solid var(--line)}
.cols h2{margin:0 0 10px}.cols p{margin:0;font-size:19px}
.gallery{display:grid;gap:16px;margin:24px 0 64px}
.cta{background:var(--fg);color:var(--bg);padding:clamp(32px,6vw,72px);border-radius:4px;margin-bottom:48px}
.cta h2{font-size:clamp(32px,5vw,64px);line-height:1;letter-spacing:-.03em;margin:0 0 14px}
.cta p{max-width:560px;color:#cfc8bb;margin:0 0 28px}
.btn{display:inline-block;background:var(--signal);color:#121212;padding:16px 26px;font-weight:700;text-decoration:none}
footer{display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px;padding:24px 0 40px;border-top:1px solid var(--line)}
footer a{text-decoration:none}
"""


def case_page(data, c, lang):
    t = TXT[lang]
    other = "es" if lang == "pt" else "pt"
    tit = c["titulo_" + lang] or c["titulo_pt"]
    url = SITE + case_path(c, lang)
    desafio = real(c.get("desafio_" + lang)) or real(c.get("desafio_pt"))
    solucao = real(c.get("solucao_" + lang)) or real(c.get("solucao_pt"))
    entregas = real(c.get("entregas_" + lang)) or real(c.get("entregas_pt"))
    desc = clip(t["case_desc"].format(cli=c["cliente"], tit=tit, cat=cat(c, lang), d=desafio))
    full_title = f"{c['cliente']} · {tit} | Labamba Studio"
    wa = "https://wa.me/" + re.sub(r"\D", "", data["contato"]["whatsapp"]) + "?text=" + quote(t["wa"].format(c=f"{c['cliente']} · {tit}"))
    def stem(x):
        return re.sub(r"-\d+$", "", x.rsplit(".", 1)[0])
    imgs = [c["capa"]] + [g for g in (c.get("galeria") or []) if stem(g) != stem(c["capa"])]
    alt_base = f"{c['cliente']} · {tit}"
    gallery = "\n".join(f'<img src="{esc(quote(g))}" alt="{esc(alt_base)} ({i + 2})" loading="lazy">'
                        for i, g in enumerate(imgs[1:]))
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "CreativeWork", "name": f"{c['cliente']} · {tit}", "url": url, "inLanguage": t["lang"],
             "genre": cat(c, lang), "description": clip(f"{desafio} {solucao}", 300),
             "image": [img_url(i) for i in imgs],
             "creator": {"@type": "ProfessionalService", "@id": SITE + "/#studio", "name": "Labamba Studio", "url": SITE + "/"},
             "author": {"@type": "Person", "@id": SITE + "/#victor", "name": "Victor Renan", "alternateName": "Labamba"},
             "about": {"@type": "Brand", "name": c["cliente"]}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Labamba Studio", "item": SITE + t["home"]},
                {"@type": "ListItem", "position": 2, "name": t["foot"], "item": SITE + t["home"] + "#portfolio"},
                {"@type": "ListItem", "position": 3, "name": f"{c['cliente']} · {tit}", "item": url}]},
        ],
    }
    cols = "\n".join(f'    <div><h2 class="mono muted">{h}</h2><p>{esc(v)}</p></div>'
                     for h, v in ((t["challenge"], desafio), (t["solution"], solucao), (t["scope"], entregas)) if v)
    others = "\n".join(f'<a href="{case_path(o, lang)}">{esc(o["cliente"])} · {esc(o["titulo_" + lang] or o["titulo_pt"])}</a>'
                       for o in data["cases"] if o is not c)
    return f"""<!doctype html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="pt-BR" href="{SITE}{case_path(c, 'pt')}">
<link rel="alternate" hreflang="es" href="{SITE}{case_path(c, 'es')}">
<link rel="alternate" hreflang="x-default" href="{SITE}{case_path(c, 'pt')}">
<meta property="og:type" content="article">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{esc(img_url(c['capa']))}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="Labamba Studio">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F1ECE3">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 23 23'%3E%3Crect width='10' height='10' fill='%23121212'/%3E%3Crect y='13' width='10' height='10' fill='%23121212'/%3E%3Crect x='13' y='13' width='10' height='10' fill='%23FF2E93'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400..800&family=Geist+Mono:wght@400;500&display=swap">
<style>{CASE_CSS}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<div class="wrap">
<header>
  <a class="logo" href="{t['home']}">LABAMBA<i></i></a>
  <nav class="mono"><a href="{t['home']}#portfolio">{t['back']}</a><a href="{case_path(c, other)}" hreflang="{TXT[other]['lang']}" title="{t['other_label']}">{t['other']}</a></nav>
</header>
<main>
  <section class="hero">
    <span class="mono tag">{esc(cat(c, lang))}</span> <span class="mono muted">&nbsp;{esc(c['cliente'])}</span>
    <h1>{esc(tit)}</h1>
  </section>
  <img class="cover" src="{esc(quote(c['capa']))}" alt="{esc(alt_base)}" fetchpriority="high">
  <section class="cols">
{cols}
  </section>
  <section class="gallery">
{gallery}
  </section>
  <section class="cta">
    <h2>{t['cta_t']}</h2>
    <p>{t['cta_p']}</p>
    <a class="btn" href="{esc(wa)}" target="_blank" rel="noopener">{t['cta_b']}</a>
  </section>
  <nav class="mono muted" style="display:flex;flex-wrap:wrap;gap:8px 18px;margin-bottom:32px"><span>{t['foot']}:</span>
{others}
  </nav>
</main>
<footer class="mono muted">
  <span>Labamba Studio · Goiânia, Brasil</span>
  <span><a href="{esc(data['contato']['linkedin'])}" target="_blank" rel="noopener">LinkedIn ↗</a> &nbsp; <a href="https://wa.me/{re.sub(r'[^0-9]', '', data['contato']['whatsapp'])}" target="_blank" rel="noopener">WhatsApp ↗</a></span>
</footer>
</div>
</body>
</html>
"""


def sitemap(data):
    def entry(pt, es, prio):
        alts = (f'<xhtml:link rel="alternate" hreflang="pt-BR" href="{SITE}{pt}"/>'
                f'<xhtml:link rel="alternate" hreflang="es" href="{SITE}{es}"/>'
                f'<xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{pt}"/>')
        return "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod><priority>{prio}</priority>{alts}</url>\n"
                       for u in (pt, es))
    body = entry("/", "/es/", "1.0")
    for c in data["cases"]:
        body += entry(case_path(c, "pt"), case_path(c, "es"), "0.8")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + body + "</urlset>\n")


ROBOTS = f"""# Labamba Studio: buscadores e IAs são bem-vindos
User-agent: *
Allow: /

User-agent: GPTBot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

Sitemap: {SITE}/sitemap.xml
"""


def write(path, text):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or p.read_text(encoding="utf-8") != text:
        p.write_text(text, encoding="utf-8")
        print("atualizado:", path)


def main():
    data = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))
    src = (ROOT / "index.html").read_text(encoding="utf-8")
    write("index.html", build_index(src, data, "pt"))
    write("es/index.html", build_index(src, data, "es"))
    keep = set()
    for c in data["cases"]:
        for lang in ("pt", "es"):
            rel = case_path(c, lang).strip("/") + "/index.html"
            keep.add(rel)
            write(rel, case_page(data, c, lang))
    # apaga páginas de cases que saíram do content.json
    for d in ("cases", "es/casos"):
        for f in (ROOT / d).glob("*/index.html") if (ROOT / d).exists() else []:
            rel = f.relative_to(ROOT).as_posix()
            if rel not in keep:
                f.unlink()
                f.parent.rmdir()
                print("removido:", rel)
    write("sitemap.xml", sitemap(data))
    write("robots.txt", ROBOTS)


if __name__ == "__main__":
    main()
