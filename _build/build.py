#!/usr/bin/env python3
"""Builds the gardnermr.com pages. Run: python3 _build/build.py
Each page = shared header + body from _build/pages/<slug>.html + shared footer.
Edit the page body files, then run this script. Netlify serves the output."""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = os.path.join(ROOT, "_build", "pages")
SITE = "https://gardnermr.com"
BOOK = "/book/"
CLASS = "https://webinar.gardner-mr.com/medicare101?utm_source=website&utm_medium=cta&utm_campaign=medicare101&utm_content="
CLASS_POSTS = ("still-working-at-65-do-you-need-part-b", "turning-65-in-new-braunfels-medicare-checklist", "medicare-supplement-vs-medicare-advantage")

def class_box(where, heading="Not ready to talk yet? Start with a free class."):
    return (f'<aside class="class-box"><div><span class="eyebrow">Free Medicare 101 class</span><h3>{heading}</h3>'
            '<p>Live on Zoom, about 45 minutes plus Q&amp;A. Tuesdays at 11 AM and 6 PM, Thursdays at 6 PM, Saturdays at 11 AM (Central). Free, with no sales pitch.</p></div>'
            f'<a class="btn btn-blue" href="{CLASS}{where}">Save My Seat</a></aside>')
PHONE = "(830) 360-9673"
TEL = "tel:+18303609673"
TPMO = ("We do not offer every plan available in your area. Currently we represent 7 organizations "
        "which offer 45 products in your area. Please contact Medicare.gov or 1-800-MEDICARE to get "
        "information on all of your options.")

# slug, output path, title, description, nav key
PAGE_LIST = [
    ("home", "index.html", "Gardner Medicare & Retirement | Medicare & Health Insurance, New Braunfels TX",
     "Independent, family-run insurance agency in New Braunfels, TX. Free help with Medicare, retirement income, and health insurance for individuals, families and small businesses.", ""),
    ("medicare", "medicare/index.html", "Medicare Help in New Braunfels, TX | Gardner Medicare & Retirement",
     "Turning 65 or already on Medicare? Learn how Parts A, B, C and D, Medicare Supplement and Medicare Advantage work, plus key enrollment dates. Free local help.", "medicare"),
    ("business-owners", "business-owners/index.html", "Retiring Soon? Medicare for Business Owners & High Earners | Gardner Medicare & Retirement",
     "Still working at 65, selling a business, or paying IRMAA? How Medicare works with employer coverage, COBRA, HSAs and higher incomes. Free consultation.", "business-owners"),
    ("retirement", "retirement/index.html", "Retirement Income & Life Insurance | Gardner Medicare & Retirement",
     "Turn savings into dependable income and protect what you've built with annuities and life insurance. Independent help in New Braunfels, TX.", "retirement"),
    ("health-insurance", "health-insurance/index.html", "Health Insurance Under 65 & Small Business Plans | Gardner Medicare & Retirement",
     "Individual and family health insurance before Medicare, plus group health benefits for small businesses. Independent agency in New Braunfels, TX.", "health-insurance"),
    ("about", "about/index.html", "About CJ & Maryssa Gardner | Gardner Medicare & Retirement",
     "Meet the family behind Gardner Medicare & Retirement, an independent insurance agency in New Braunfels, Texas.", "about"),
    ("resources", "resources/index.html", "Free Medicare Guides & Resources | Gardner Medicare & Retirement",
     "Free printable Medicare guides: Turning 65 Roadmap and Medicare Supplement vs. Medicare Advantage. Plus 2027 Medicare numbers, videos and official sources.", "resources"),
    ("calculators", "calculators/index.html", "Medicare Part B & Part D Late Penalty Calculators (2027) | Gardner Medicare & Retirement",
     "Free calculators to estimate the Medicare Part B and Part D late enrollment penalty, using 2027 numbers from CMS and the Medicare & You handbook.", "resources"),
    ("numbers-2027", "2027-medicare-numbers/index.html", "2027 Medicare & Social Security Numbers | Gardner Medicare & Retirement",
     "2027 Part B premium, deductibles, IRMAA brackets, Part D cap and Social Security cost-of-living adjustment, from CMS and SSA.", "numbers"),
    ("book", "book/index.html", "Book a Free Consultation | Gardner Medicare & Retirement",
     "Pick a time for a free, no-pressure call or meeting about Medicare, retirement income or health insurance.", "book"),
    ("notfound", "404.html", "Page Not Found | Gardner Medicare & Retirement", "Page not found.", ""),
    ("privacy", "privacy/index.html", "Privacy & Disclaimers | Gardner Medicare & Retirement",
     "Privacy notice and disclaimers for Gardner Medicare & Retirement.", ""),
]

NAV = [("medicare", "/medicare/", "Medicare"), ("business-owners", "/business-owners/", "Retiring Soon"),
       ("retirement", "/retirement/", "Retirement"), ("health-insurance", "/health-insurance/", "Under 65 Health Insurance"),
       ("about", "/about/", "About"), ("resources", "/resources/", "Resources")]

SCHEMA = {
    "@context": "https://schema.org", "@type": "InsuranceAgency", "name": "Gardner Medicare & Retirement",
    "url": SITE + "/", "logo": SITE + "/icon-512.png", "image": SITE + "/og-image.jpg",
    "telephone": "+1-830-360-9673", "email": "info@gardnermr.com", "foundingDate": "2023-04",
    "address": {"@type": "PostalAddress", "addressLocality": "New Braunfels", "addressRegion": "TX", "addressCountry": "US"},
    "areaServed": ["New Braunfels, TX", "San Antonio, TX", "Seguin, TX", "San Marcos, TX", "Boerne, TX", "Schertz, TX", "Canyon Lake, TX"],
    "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "09:00", "closes": "18:00"}],
    "sameAs": ["https://www.facebook.com/thegardnermr", "https://www.instagram.com/thegardnermr/",
               "https://www.youtube.com/@thegardnermr", "https://www.tiktok.com/@thegardnermr",
               "https://www.linkedin.com/company/gardnermr"],
}

# Blog posts: slug, title, meta description, date, one-line summary. Body lives in _build/pages/blog/<slug>.html
POSTS = [
    ("still-working-at-65-do-you-need-part-b", "Still Working at 65: Do You Need Medicare Part B?",
     "If you're still working at 65, you may be able to delay Part B. How the 20-employee rule, the 8-month window, COBRA and HSAs work in 2027.",
     "2026-12-11", "How employer size, the 8-month window, COBRA and HSAs decide when to sign up."),
    ("2027-irmaa-brackets", "2027 IRMAA Brackets: What Higher Earners Pay for Medicare",
     "The 2027 IRMAA brackets for Medicare Part B, based on 2025 income, and how to ask Social Security to lower IRMAA after retirement.",
     "2026-12-11", "The 2027 income brackets, what each pays for Part B, and how to appeal after retiring."),
    ("turning-65-in-new-braunfels-medicare-checklist", "Turning 65 in New Braunfels? Your Medicare Checklist",
     "A step-by-step Medicare checklist for turning 65 in New Braunfels and the Comal County area: sign-up window, coverage dates and local help.",
     "2026-12-11", "Your sign-up window, when coverage starts, and what to do month by month."),
    ("medicare-supplement-vs-medicare-advantage", "Medicare Supplement vs. Medicare Advantage: How to Choose",
     "How Medicare Supplement (Medigap) and Medicare Advantage compare on doctors, costs, drug coverage, travel and switching later.",
     "2026-12-11", "The two paths side by side, and the questions that decide which fits you."),
]

def esc(s): return s.replace("&", "&amp;").replace('"', "&quot;")

def head(title, desc, url):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" type="image/png" sizes="512x512" href="/icon-512.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Gardner Medicare &amp; Retirement">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/og-image.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600&family=Montserrat:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v=10">
"""

def header(active):
    links = "".join(
        f'<a href="{href}"' + (' aria-current="page"' if key == active else "") + f">{label}</a>"
        for key, href, label in NAV)
    return f"""</head>
<body>
<header class="top"><div class="wrap">
  <a class="logo" href="/"><img src="/assets/logo-navy.png?v=2" alt="Gardner Medicare &amp; Retirement" height="54"></a>
  <nav class="nav" id="nav">{links}</nav>
  <div class="top-cta">
    <a class="top-phone" href="{TEL}">{PHONE}</a>
    <a class="btn btn-blue" href="{BOOK}">Book a Free Call</a>
    <button class="menu-btn" aria-expanded="false" aria-controls="nav" onclick="var n=document.getElementById('nav');var o=n.classList.toggle('open');this.setAttribute('aria-expanded',o);this.textContent=o?'Close':'Menu'">Menu</button>
  </div>
</div></header>
<main>
"""

def cta():
    return f"""<section class="dark cta"><div class="wrap">
  <span class="eyebrow">Free consultation</span>
  <h2>Let's talk it through.</h2>
  <p class="lead">One conversation, no cost and no pressure. We'll look at where you are, answer your questions, and lay out your options.</p>
  <div class="btns"><a class="btn btn-blue" href="{BOOK}">Book a Free Call</a><a class="btn btn-line" href="{TEL}">Call or Text {PHONE}</a></div>
  <p class="tpmo">{TPMO}</p>
</div></section>
"""

def footer():
    return f"""</main>
<footer class="foot"><div class="wrap">
  <div>
    <img src="/assets/logo-chrome.png" alt="Gardner Medicare &amp; Retirement" loading="lazy">
    <p>An independent, family-run insurance agency based in New Braunfels, Texas.</p>
    <p style="margin-top:12px;font-style:italic">Faith | Family | Future</p>
  </div>
  <div><h4>Help with</h4>
    <a href="/medicare/">Medicare</a><a href="/business-owners/">Retiring soon &amp; business owners</a>
    <a href="/retirement/">Retirement income</a><a href="/health-insurance/">Under 65 health insurance</a>
    <a href="/2027-medicare-numbers/">2027 Medicare numbers</a></div>
  <div><h4>Company</h4>
    <a href="/about/">About us</a><a href="/resources/">Resources</a><a href="/book/">Book a free call</a><a href="/privacy/">Privacy &amp; disclaimers</a></div>
  <div><h4>Contact</h4>
    <a href="{TEL}">{PHONE}</a><a href="mailto:info@gardnermr.com">info@gardnermr.com</a>
    <span style="display:block;margin-top:8px">Mon–Fri, 9 AM–6 PM</span>
    <a href="https://www.facebook.com/thegardnermr" rel="noopener">Facebook</a><a href="https://www.instagram.com/thegardnermr/" rel="noopener">Instagram</a>
    <a href="https://www.youtube.com/@thegardnermr" rel="noopener">YouTube</a><a href="https://www.linkedin.com/company/gardnermr" rel="noopener">LinkedIn</a></div>
  <div class="legal">
    <p>{TPMO}</p>
    <p>Gardner Medicare &amp; Retirement is an independent insurance agency. Not affiliated with or endorsed by the U.S. government or the federal Medicare program. We do not provide investment, tax or legal advice.</p>
    <p>&copy; 2026 Gardner Medicare &amp; Retirement</p>
  </div>
</div></footer>
<div class="callbar"><a href="{TEL}">Call or Text</a><a href="{BOOK}">Book a Free Call</a></div>
</body>
</html>
"""

def build():
    urls = []
    idx = "".join(f'<a class="card" href="/blog/{p[0]}/"><span class="eyebrow" style="margin-bottom:8px">December 11, 2026</span><h3>{p[1].replace("&", "&amp;")}</h3><p>{p[4]}</p><span class="more">Read the article &rarr;</span></a>' for p in POSTS)
    open(os.path.join(PAGES, "blog-index.html"), "w").write(
        '<section class="dark page-hero"><div class="wrap"><span class="eyebrow">Articles</span><h1>Medicare &amp; retirement, answered.</h1>'
        '<p class="lead">Straightforward articles on Medicare, turning 65 and retirement income, written by our team and checked against official sources.</p></div></section>'
        f'<section><div class="wrap"><div class="grid g2">{idx}</div></div></section>')
    pages = list(PAGE_LIST) + [("blog-index", "blog/index.html", "Medicare & Retirement Articles | Gardner Medicare & Retirement",
        "Articles on Medicare, turning 65, IRMAA and retirement income from Gardner Medicare & Retirement in New Braunfels, TX.", "resources")]
    pages += [("blog/" + p[0], f"blog/{p[0]}/index.html", p[1] + " | Gardner Medicare & Retirement", p[2], "resources") for p in POSTS]
    for slug, out, title, desc, active in pages:
        body = open(os.path.join(PAGES, slug + ".html")).read()
        body = body.replace("{{BOOK}}", BOOK).replace("{{TEL}}", TEL).replace("{{PHONE}}", PHONE)
        body = re.sub(r"\{\{CLASS:([a-z0-9-]+)\}\}", lambda m: CLASS + m.group(1), body)
        body = re.sub(r"\{\{CLASSBOX:([a-z0-9-]+)\}\}", lambda m: class_box(m.group(1)), body)
        url = SITE + "/" + (out[:-len("index.html")])
        extra = ""
        if slug == "home":
            extra = '<script type="application/ld+json">' + json.dumps(SCHEMA) + "</script>\n"
        if slug.startswith("blog/"):
            ps = slug[5:]
            post = [x for x in POSTS if x[0] == ps][0]
            extra += '<script type="application/ld+json">' + json.dumps({
                "@context": "https://schema.org", "@type": "BlogPosting", "headline": post[1], "description": post[2],
                "datePublished": post[3], "dateModified": post[3], "mainEntityOfPage": url,
                "author": {"@type": "Person", "name": "CJ Gardner", "jobTitle": "Founder & CEO", "url": SITE + "/about/"},
                "publisher": {"@type": "Organization", "name": "Gardner Medicare & Retirement", "logo": {"@type": "ImageObject", "url": SITE + "/icon-512.png"}},
                "image": SITE + "/og-image.jpg"}) + "</script>\n"
            others = [x for x in POSTS if x[0] != ps][:3]
            body = (f'<section class="dark page-hero"><div class="wrap"><span class="eyebrow"><a href="/blog/" style="color:inherit;text-decoration:none">Articles</a></span>'
                    f'<h1>{post[1].replace("&", "&amp;")}</h1><p class="byline">By CJ Gardner, Founder &amp; CEO · December 11, 2026</p></div></section>'
                    f'<section><div class="wrap prose article">{body}{class_box({"still-working-at-65-do-you-need-part-b":"blog-still-working","turning-65-in-new-braunfels-medicare-checklist":"blog-turning65","medicare-supplement-vs-medicare-advantage":"blog-supp-vs-adv"}[ps]) if ps in CLASS_POSTS else ""}</div></section>'
                    '<section class="paper"><div class="wrap"><span class="eyebrow">Keep reading</span><div class="grid g3" style="margin-top:20px">'
                    + "".join(f'<a class="card" href="/blog/{o[0]}/"><h3>{o[1].replace("&", "&amp;")}</h3><p>{o[4]}</p><span class="more">Read &rarr;</span></a>' for o in others)
                    + '</div></div></section>')
        m = re.search(r"<!--FAQ(.*?)-->", body, re.S)
        if m:
            extra += '<script type="application/ld+json">' + m.group(1).strip() + "</script>\n"
            body = body.replace(m.group(0), "")
        html = head(title, desc, url) + extra + header(active) + body + (cta() if slug not in ("book", "privacy", "notfound") else "") + footer()
        path = os.path.join(ROOT, out)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w").write(html)
        if slug not in ("privacy", "notfound"):
            urls.append(url)
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    urls += [SITE + "/resources/guides/turning-65-roadmap.pdf", SITE + "/resources/guides/medicare-supplement-vs-medicare-advantage.pdf"]
    sm += "".join(f"  <url><loc>{u}</loc><lastmod>2026-12-11</lastmod></url>\n" for u in urls) + "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w").write(sm)
    print("built", len(pages), "pages")

if __name__ == "__main__":
    build()
