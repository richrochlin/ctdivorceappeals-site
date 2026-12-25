import json, os, sys, datetime
OUT = sys.argv[1]
DOMAIN = "https://www.ctdivorceappeals.com"
NAME = "Rich Rochlin"
FIRM = "Rich Rochlin Law Group, LLC"
PHONE = "(860) 357-9158"
PHONE_TEL = "+18603579158"

OFFICES_L = [("West Hartford","10 N Main St #3","West Hartford, CT 06107","(860) 357-9158","+18603579158"),
 ("Middletown","124 Washington Street, Suite 300","Middletown, CT 06457","(860) 357-9158","+18603579158"),
 ("Bristol","5 Maple St","Bristol, CT 06010","(860) 847-8537","+18608478537")]
OFFICES = "".join(f'<p>{n}<br>{a}<br>{c}<br><a href="tel:{t}">{ph}</a></p>' for n,a,c,ph,t in OFFICES_L)
NAV = [("index.html","Home"),("flat-fee-appeals.html","Flat fees"),
       ("custody-appeals.html","Custody appeals"),("alimony-property-division-appeals.html","Alimony and property appeals"),
       ("divorce-appeal-deadline.html","The 20-day deadline"),
       ("ct-divorce-appeal-process.html","The appeal process"),("for-lawyers.html","For family lawyers"),
       ("about.html","About"),("faq.html","FAQ"),("contact.html","Contact")]

# Landing pages: in the sitemap, not in the menus
LANDING = [("lost-divorce-trial.html","Lost your divorce trial")]

import hashlib
CSSV = hashlib.md5(open(os.path.join(OUT,'style.css'),'rb').read()).hexdigest()[:8]
LANDING_CSS = '\n<link rel="stylesheet" href="landing.css?v=' + hashlib.md5(open(os.path.join(OUT,'landing.css'),'rb').read()).hexdigest()[:8] + '">'
FOOTNAV = NAV[1:]
TOPNAV = [("flat-fee-appeals.html","Flat Fees"),("ct-divorce-appeal-process.html","The Process"),("for-lawyers.html","For Lawyers"),("about.html","About"),("faq.html","FAQ")]
FONTS_URL = "https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Inter:wght@400;500;600&display=swap"
FONT_LINK = f'<link href="{FONTS_URL}" rel="stylesheet">'
# Home page loads fonts without blocking first paint (kept from the live site)
FONT_LINK_ASYNC = f'<link href="{FONTS_URL}" rel="stylesheet" media="print" onload="this.media=\'all\'">\n  <noscript>{FONT_LINK}</noscript>'
def page(fn, title, desc, h1crumb, body, schema=None, landing=False):
    # landing=True: no site menu and a short footer, so the page asks for one thing
    nav = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h==fn else ""}>{t}</a>' for h,t in TOPNAV)
    canon = DOMAIN + "/" + ("" if fn=="index.html" else fn)
    crumbs = ""
    ld = []
    if fn != "index.html":
        crumbs = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a> &nbsp;/&nbsp; {h1crumb}</nav>'
        ld.append({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
            {"@type":"ListItem","position":1,"name":"Home","item":DOMAIN+"/"},
            {"@type":"ListItem","position":2,"name":h1crumb,"item":canon}]})
    if schema: ld += schema
    ldtags = "".join(f'<script type="application/ld+json">{json.dumps(x)}</script>' for x in ld)
    body = body.replace("{CRUMBS}", crumbs)
    offices = "".join(f'<p>{n}<br>{a}<br>{c}<br><a href="tel:{t}" style="display:inline">{ph}</a></p>' for n,a,c,ph,t in OFFICES_L)
    legal = f'''<p class="legal">Attorney advertising. This website is general information about Connecticut family appeals and is not legal advice. Appeal deadlines are short and strict; do not rely on this site to calculate yours. Contacting this office does not create an attorney-client relationship. Flat fees are set in a written agreement after review of your case; court filing fees and transcript costs are separate. Prior results do not guarantee a similar outcome. Best Lawyers and Super Lawyers recognitions are awarded by those organizations; see their websites for selection methodology.</p>'''
    menu_nav = f'''<nav class="main" id="mainnav" aria-label="Main">{nav}<a class="navcta" href="contact.html">Consultation</a></nav>''' if not landing else ""
    menu_btn = '''<button class="menu" aria-expanded="false" aria-controls="mainnav" aria-label="Menu"><i></i><i></i><i></i></button>''' if not landing else ""
    menu_js = '''<script>(()=>{const h=document.getElementById('top'),b=h.querySelector('.menu');b.addEventListener('click',()=>{const o=h.classList.toggle('open');b.setAttribute('aria-expanded',o)});})();</script>''' if not landing else ""
    footer = f'''<footer><div class="wrap">
<div><b class="f">{NAME}</b><p>Flat-fee divorce and family appeals in the Connecticut Appellate and Supreme Courts.</p><p>{FIRM}<br><a href="https://www.richrochlinlaw.com/" style="display:inline">richrochlinlaw.com</a></p></div>
<div><h4>Practice</h4>{"".join(f'<a href="{h}">{t}</a>' for h,t in FOOTNAV[:6])}</div>
<div><h4>Firm</h4>{"".join(f'<a href="{h}">{t}</a>' for h,t in FOOTNAV[6:])}<a href="tel:{PHONE_TEL}">{PHONE}</a></div>
<div><h4>Offices</h4>{offices}</div>
{legal}
</div></footer>''' if not landing else f'''<footer class="lp-foot"><div class="wrap"><p>{FIRM}, 10 N Main St #3, West Hartford, CT 06107. <a href="tel:{PHONE_TEL}">{PHONE}</a></p><p><a href="index.html">{DOMAIN.replace("https://www.","")}</a></p>{legal}</div></footer>'''
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{"" if fn=="404.html" else f'<link rel="canonical" href="{canon}">'}
<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME} | Connecticut Divorce Appeals"><meta property="og:locale" content="en_US"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{DOMAIN}/img/share.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{title}"><meta name="twitter:description" content="{desc}"><meta name="twitter:image" content="{DOMAIN}/img/share.jpg">
<meta name="geo.region" content="US-CT">{'<meta name="google-site-verification" content="IVRf3x62OZeZtcyi7PXLCuPjO0CvjyJGMiXOwqUK5lg">' if fn=='index.html' else ''}
<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="icon" href="favicon-32.png" sizes="32x32" type="image/png"><link rel="apple-touch-icon" href="apple-touch-icon.png">
{'<link rel="preload" as="image" href="img/hero.jpg" fetchpriority="high">' if fn=='index.html' else ''}
<meta name="robots" content="{"noindex,follow" if fn=="404.html" else "index,follow,max-image-preview:large"}">{'<base href="/">' if fn=="404.html" else ""}
<meta name="theme-color" content="#0e1b2c">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{FONT_LINK if fn!="index.html" else FONT_LINK_ASYNC}
<link rel="stylesheet" href="style.css?v={CSSV}">{LANDING_CSS if landing else ""}
{ldtags}
</head>
<body{' class="lp"' if landing else ''}>
<header class="top" id="top"><div class="wrap">
<a class="brand" href="index.html"><b>{NAME}</b><small>Connecticut Divorce Appeals</small></a>
{menu_nav}
<a class="phone" href="tel:{PHONE_TEL}"><small>20-day deadline? Call</small>{PHONE}</a>
<a class="mcall" href="tel:{PHONE_TEL}">Call</a>
{menu_btn}
</div></header>
<main>
{body}
</main>
{footer}
{menu_js}
<script>(function (w,d,s,v,odl){{(w[v]=w[v]||{{}})['odl']=odl;;
var f=d.getElementsByTagName(s)[0],j=d.createElement(s);j.async=true;
j.src='https://intaker.azureedge.net/widget/chat.min.js';
f.parentNode.insertBefore(j,f);
}})(window, document, 'script','Intaker', 'richrochlin');
</script>
</body>
</html>'''
    open(os.path.join(OUT, fn), "w").write(html)

def head(kicker, h1, lead):
    return f'<section class="pagehead"><div class="wrap">{{CRUMBS}}<p class="kicker">{kicker}</p><h1>{h1}</h1><p class="lead">{lead}</p></div></section>'


# ======================= Divorce appeals content =======================
FEES = {"eval":"$990","app_std":"$14,950","app_cx":"$19,950","ae_std":"$12,450","ae_cx":"$17,450"}

STEPS = [
 ("Judgment, and the 20-day clock","In most Connecticut family cases you have 20 days from notice of the judgment or order to file an appeal. Certain post-judgment motions filed within that period, such as a motion to reargue, can restart the clock. Miss it and the right to appeal is usually gone."),
 ("Filing the appeal","The appeal is filed with the Appellate Court, with the filing fee. Within days come the docketing statement, the preliminary statement of issues and the order for transcripts. Many family appeals are also scheduled for a pre-argument conference, an early chance to settle."),
 ("The record and the brief","Once the transcripts are delivered, the appellant usually has 45 days to file the brief and appendix. The brief is where appeals are won: the issues, the standard of review and every point tied to a page of the record."),
 ("Response, reply and argument","The appellee files a responsive brief, and the appellant may reply. The court then hears oral argument or decides on the briefs. A loss in the Appellate Court can be taken to the Connecticut Supreme Court only if that court grants certification."),
]
steps_html = '<ol class="steps">' + "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a,b in STEPS) + "</ol>"

FAQ = [
 ("How long do I have to appeal a divorce judgment in Connecticut?","Generally 20 days from the date notice of the judgment or decision is given, under Practice Book section 63-1. Some motions filed within that period can create a new appeal period, and some cannot. Because the deadline is jurisdictional in practice and the exceptions are technical, call as soon as you receive the decision."),
 ("What does the flat fee include?","All of the legal work in the Appellate Court, start to finish: the appeal filing, docketing statement and preliminary statement of issues, the transcript order, every brief including the reply brief, responses to the other side's motions, motions for articulation, stays and review, the pre-argument conference and oral argument. Out-of-pocket costs are extra: the court filing fee, transcripts from the court reporter and similar charges, which you pay at cost. Every term is set out in a written fee agreement before work begins."),
 ("Why flat fees for appeals?","Because an appeal is a defined project with a known path. Once the record is closed, the work can be scoped in advance, so you can know the full legal fee before you decide whether to appeal. Rich uses modern research and drafting technology to work efficiently, and a flat fee means that efficiency lowers your cost instead of being billed by the hour. Every argument and every citation is checked and signed by Rich."),
 ("Can I win an appeal of a divorce or custody decision?","Sometimes, but most family appeals are hard. Trial judges have broad discretion in alimony, property division and custody, and the Appellate Court reverses only for legal error or a clear abuse of that discretion. That is why we start with a flat-fee evaluation: you get a candid written assessment of whether there is an issue worth appealing before you commit to the full fee."),
 ("Does filing an appeal stop the orders from taking effect?","Not all of them. In family cases there is no automatic stay of orders for periodic alimony, support, custody or visitation, so those orders stay in effect during the appeal unless a court orders otherwise. Other orders, such as some property orders, may be stayed. Whether to seek or oppose a stay is one of the first decisions in any family appeal."),
 ("My ex filed the appeal. Can you defend it?","Yes. Defending a judgment is often the stronger position, because the standard of review favors the trial court. We offer a flat fee for appellees as well."),
 ("I lost at trial with another lawyer. Can you take the appeal?","Yes. Many appeals are handled by a lawyer other than trial counsel, and fresh eyes on the record are often an advantage. Your trial lawyer remains a valuable source of information, and we coordinate with them."),
 ("What can be raised on appeal?","Generally only issues that were raised and preserved at trial, decided on the record that was made there. New evidence is not presented on appeal. If the judge's reasoning is unclear, a motion for articulation may be needed to clarify the record before the brief is written."),
]
def faq_html(items):
    return "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q,a in items)
faq_schema = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]}
ADDR = [{"@type":"PostalAddress","streetAddress":a,"addressLocality":c.split(",")[0],"addressRegion":"CT","postalCode":c.split()[-1],"addressCountry":"US"} for n,a,c,ph,t in OFFICES_L]
org_schema = {"@context":"https://schema.org","@type":["LegalService","Attorney"],"@id":DOMAIN+"/#firm","name":FIRM,"alternateName":"Connecticut Divorce Appeals","image":DOMAIN+"/img/share.jpg","logo":DOMAIN+"/apple-touch-icon.png","url":DOMAIN+"/","telephone":PHONE_TEL,
  "areaServed":{"@type":"State","name":"Connecticut"},
  "description":"Flat-fee appeals of Connecticut divorce, custody, alimony and family court decisions in the Appellate Court and Supreme Court.",
  "knowsAbout":["Divorce appeals","Family law appeals","Custody appeals","Alimony appeals","Connecticut Appellate Court","Appellate briefs"],
  "priceRange":"$990-$19,950 flat fees","founder":{"@id":DOMAIN+"/#rich"},"employee":{"@id":DOMAIN+"/#rich"},"sameAs":["https://www.richrochlinlaw.com/"],"parentOrganization":{"@type":"LegalService","name":FIRM,"url":"https://www.richrochlinlaw.com/"},"address":ADDR}
website_schema = {"@context":"https://schema.org","@type":"WebSite","@id":DOMAIN+"/#website","url":DOMAIN+"/","name":"Connecticut Divorce Appeals | Rich Rochlin","publisher":{"@id":DOMAIN+"/#firm"},"inLanguage":"en-US"}
person_schema = {"@context":"https://schema.org","@type":"Person","@id":DOMAIN+"/#rich","name":NAME,"image":DOMAIN+"/img/rich.jpg","url":DOMAIN+"/about.html","jobTitle":"Attorney","worksFor":{"@type":"LegalService","name":FIRM,"url":"https://www.richrochlinlaw.com/"},"sameAs":["https://www.richrochlinlaw.com/attorneys/rich-rochlin/"],
  "description":"Connecticut divorce trial lawyer with 26 years of practice who handles family appeals for a flat fee.","award":["Connecticut Super Lawyers 2020-2026","The Best Lawyers in America 2027, Family Law"],
  "knowsAbout":["Divorce appeals","Family law","Trial practice"]}

HAS_RICH = os.path.exists(os.path.join(OUT, "img", "rich.jpg"))
PORTRAIT = '<div class="portrait"><img src="img/rich.jpg" alt="Attorney Rich Rochlin" width="800" height="1000" loading="lazy"></div>' if HAS_RICH else ''
OFFICE_CARDS = '<div class="offices">' + "".join(f'<div><b>{n}</b><p>{a}<br>{c}<br><a href="tel:{t}">{ph}</a></p></div>' for n,a,c,ph,t in OFFICES_L) + '</div>'
CTA = f'''<section class="band cta-band"><div class="wrap">
<div><h2>The appeal clock started the day you got the decision.</h2><p>Flat-fee appeal evaluations for Connecticut family cases. Call <a href="tel:{PHONE_TEL}">{PHONE}</a>.</p></div>
<a class="btn" href="contact.html">Request an evaluation</a>
</div></section>'''

FEE_CARDS = f'''<div class="fees">
<article><p class="kicker">Step one</p><h3>Appeal evaluation</h3><p class="price">{FEES["eval"]}<small>flat</small></p>
<p>A candid written assessment of your decision and the record: the issues worth raising, the standard of review, your odds, and the deadlines that apply.</p>
<ul><li>Fully credited if you hire us for the appeal</li><li>Delivered before your appeal deadline</li><li>Includes advice on stays and post-judgment motions</li></ul></article>
<article><p class="kicker">You lost at trial</p><h3>Appellant appeal</h3><p class="price">{FEES["app_std"]}<small>standard record</small></p><p class="price" style="font-size:1.7rem">{FEES["app_cx"]}<small>complex record</small></p>
<ul><li>Appeal filing and all docketing papers</li><li>Every brief, including the reply brief</li><li>Responses to the other side's motions</li><li>Articulation, stay and review motions</li><li>Oral argument in the Appellate Court</li></ul></article>
<article><p class="kicker">You won at trial</p><h3>Appellee defense</h3><p class="price">{FEES["ae_std"]}<small>standard record</small></p><p class="price" style="font-size:1.7rem">{FEES["ae_cx"]}<small>complex record</small></p>
<ul><li>Review of the appellant's filings and the record</li><li>Appellee's brief and appendix</li><li>Responses to the other side's motions</li><li>Stay and articulation motions</li><li>Oral argument in the Appellate Court</li></ul></article>
</div>'''
INCLUDED = ["Appeal filing, docketing statement and preliminary statement of issues","Transcript order and full record review","Principal brief and appendix, and the reply brief","Responses to every motion the other side files","Motions for articulation, stays and review","Pre-argument conference","Oral argument in the Appellate Court"]
EXTRA = [("Appellate Court filing fee","at cost"),("Transcripts from the court reporter","at cost"),("Other court charges, such as copies of exhibits","at cost"),("Petition for certification to the Connecticut Supreme Court","$4,950 flat"),("Supreme Court appeal after certification","Quoted separately")]
ADDON_TABLE = '<table class="addons">' + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a,b in EXTRA) + '</table>'
INCL_HTML = '<ul class="checks">' + "".join(f"<li>{x}</li>" for x in INCLUDED) + '</ul>'

# ---------------- Offer schema on flat fee page is added via services list
def svc(name, price, desc):
    return {"@type":"Offer","name":name,"price":price.replace("$","").replace(",",""),"priceCurrency":"USD","description":desc}
fee_schema = {"@context":"https://schema.org","@type":"Service","name":"Flat-fee Connecticut divorce and family appeals","serviceType":"Family law appeal","provider":{"@id":DOMAIN+"/#firm"},"areaServed":{"@type":"State","name":"Connecticut"},
 "offers":[svc("Appeal evaluation",FEES["eval"],"Written assessment of a family court decision, credited toward the appeal"),
  svc("Appellant appeal, standard record",FEES["app_std"],"All briefing, motions and oral argument in the Connecticut Appellate Court; costs extra"),
  svc("Appellant appeal, complex record",FEES["app_cx"],"All briefing, motions and oral argument in the Connecticut Appellate Court; costs extra"),
  svc("Appellee defense, standard record",FEES["ae_std"],"Appellee brief, motions and oral argument; costs extra"),
  svc("Appellee defense, complex record",FEES["ae_cx"],"Appellee brief, motions and oral argument; costs extra")]}

def article_schema(fn, headline, desc):
    return {"@context":"https://schema.org","@type":"Article","headline":headline,"description":desc,"url":DOMAIN+"/"+fn,"image":DOMAIN+"/img/share.jpg",
     "author":{"@id":DOMAIN+"/#rich"},"publisher":{"@id":DOMAIN+"/#firm"},"datePublished":"2026-12-19","dateModified":datetime.date.today().isoformat(),"inLanguage":"en-US"}

RELATED = lambda here: '<section class="band stone"><div class="wrap"><p class="kicker">Related</p><ul class="checks">' + "".join(f'<li><a href="{h}">{t}</a></li>' for h,t in NAV[1:7] if h!=here) + '</ul></div></section>'

# ---------------- Home
cards = [
 ("alimony-property-division-appeals.html","Appeals from divorce judgments","Property division, alimony, child support and counsel fee awards, appealed or defended for one flat fee."),
 ("custody-appeals.html","Custody and parenting appeals","Custody, relocation and parenting plan decisions, where the standard of review is demanding and the stakes are highest."),
 ("flat-fee-appeals.html","Post-judgment appeals","Modification, contempt and motion to open decisions, often decided on shorter records and suited to a fixed fee."),
 ("divorce-appeal-deadline.html","Deadlines, stays and emergency motions","Many family orders take effect during an appeal. We advise on seeking, opposing or terminating a stay."),
 ("flat-fee-appeals.html","Defending your judgment","Your former spouse appealed. A flat-fee appellee brief protects the result you won at trial."),
 ("for-lawyers.html","Appellate counsel for family lawyers","We take the appeal for a flat fee; you keep the client relationship and the trial-level work."),
]
services = '<div class="services">' + "".join(f'<article><span class="n">{i+1:02d}</span><h3><a href="{h}">{t}</a></h3><p>{d}</p></article>' for i,(h,t,d) in enumerate(cards)) + '</div>'
meet_left = PORTRAIT or '<div class="panel"><p><strong>26 years</strong> in practice</p></div>'

home = f'''<section class="hero"><div class="wrap">
<p class="kicker">Connecticut divorce and family appeals</p>
<h1>Appeal your divorce decision for a flat fee you know up front.</h1>
<p class="lead">Rich Rochlin is a Connecticut divorce trial lawyer who handles family appeals in the Appellate and Supreme Courts for a fixed price. You know what the full appeal will cost you before deciding to proceed.</p>
<div class="cta"><a class="btn" href="contact.html">Request an appeal evaluation</a><a class="btn ghost" href="flat-fee-appeals.html">See the flat fees</a></div>
</div></section>
<section class="creds"><div class="wrap">
<div><b>{FEES["eval"]}</b><span>flat-fee appeal evaluation, credited toward the appeal</span></div>
<div><b>20 days</b><span>the usual deadline to appeal a Connecticut family judgment</span></div>
<div><b>26 years</b><span>in practice, including contested divorce trials</span></div>
<div><b>Best Lawyers</b><span>The Best Lawyers in America, 2027, Family Law</span></div>
</div></section>
<section class="band"><div class="wrap">
<div class="split center"><div><p class="kicker">What we handle</p><h2>Appeals from every kind of Connecticut family decision</h2></div>
<p class="lead">For parties who lost and want a second look, parties defending a judgment they won, and family lawyers who want appellate counsel.</p></div>
{services}
</div></section>
<section class="band stone"><div class="wrap split center">
<div>{meet_left}</div>
<div><p class="kicker">A trial lawyer reading the record</p>
<h2>Appeals are won on the record. He knows how family records are made.</h2>
<p>Rich Rochlin has tried contested divorce and custody cases for years. He knows what a family judge has to find, how financial affidavits and valuation testimony come in, and where trial records tend to have gaps. That is what an appeal turns on: whether the error is in the record, whether it was preserved, and whether it mattered.</p>
<blockquote>Most family appeals should not be filed. The ones that should deserve a brief that is precise, short and tied to the record.</blockquote>
<p><a class="more" href="about.html">About Rich</a></p></div>
</div></section>
<section class="band"><div class="wrap">
<div class="split center"><div><p class="kicker">Flat fees</p><h2>One price, set before you commit</h2></div>
<p class="lead">Hourly appeals can run far past the first estimate. We work quickly and efficiently, so we can price yours as a project, in a written agreement, after we review your case. <a href="flat-fee-appeals.html">How the flat fee works</a>.</p></div>
{FEE_CARDS}
<p class="note" style="margin-top:20px"><strong>One flat fee covers all the briefing, motions and responses, and the argument.</strong> Out-of-pocket costs such as the court filing fee and transcripts are extra, at cost. The complexity tier is set in writing after the evaluation, based on the length of the record and the issues.</p>
</div></section>
<section class="band dark"><div class="wrap">
<div class="split center"><div><p class="kicker">The process</p><h2>How a Connecticut family appeal moves</h2></div>
<p class="lead">From judgment to decision, most appeals take many months. The first 20 days matter most. <a href="ct-divorce-appeal-process.html">Read the full guide</a>.</p></div>
{steps_html}
</div></section>
<section class="band"><div class="wrap split wide">
<div><p class="kicker">Why flat fees work for appeals</p><h2>Efficient work should cost you less.</h2>
<p>An appeal is decided on a closed record, so it can be scoped in advance. Rich uses modern legal research and drafting technology to review transcripts and draft quickly, then personally writes, checks and signs every brief. Under a flat fee, that efficiency is passed on to you instead of being billed hour by hour.</p>
<ul class="checks"><li>Full legal fee known before you decide</li><li>Payments tied to milestones in the appeal</li><li>Every citation verified against the source</li><li>Every record reference checked against the transcript</li><li>A written agreement that says exactly what is included</li></ul></div>
<div><p class="kicker">Common questions</p>{faq_html(FAQ[:4])}<p style="margin-top:20px"><a class="more" href="faq.html">More questions and answers</a></p></div>
</div></section>
{CTA}'''
page("index.html","Connecticut Divorce Appeals Lawyer | Flat-Fee Appeals",
 "Flat-fee appeals of Connecticut divorce, custody and alimony decisions, handled by a divorce trial lawyer. Know the full fee before you appeal.",
 "Home", home, [org_schema, website_schema, person_schema])

# ---------------- Flat fees
ff = head("Flat fees","Flat-fee divorce and family appeals in Connecticut","Know the whole legal fee for your appeal before you decide to file. Every fee is set in a written agreement after we review your decision and the record.") + f'''
<section class="band"><div class="wrap">{FEE_CARDS}</div></section>
<section class="band stone"><div class="wrap split wide"><div>
<h2>How the flat fee works</h2>
<p><strong>Start with an evaluation.</strong> We read the decision, the key filings and the parts of the record that matter, and give you a written assessment of the issues, the standard of review and your realistic odds. If you go forward with us, the evaluation fee is credited toward the appeal.</p>
<p><strong>The tier is set in writing.</strong> A standard record is a typical divorce or post-judgment case with a trial of a few days. A complex record involves a longer trial, business or pension valuations, or several independent issues. We tell you which applies before you sign.</p>
<p><strong>You pay by milestone.</strong> A portion is due when the appeal is filed, a portion when the brief is filed, and the balance before oral argument. If the appeal ends early, for example by settlement at the pre-argument conference, you do not pay for stages that were not reached.</p>
<p><strong>Why we can do it.</strong> We work quickly and efficiently, using modern research and drafting technology under Rich's direct review. That lets us quote one price for the whole appeal instead of billing every hour.</p>
<h3 style="margin-top:40px">Included in the flat fee</h3>{INCL_HTML}
<p class="note">Each step has its own deadline under the Connecticut Practice Book, starting with the papers due within 10 days of filing the appeal. <a href="divorce-appeal-deadline.html">See the deadlines after filing</a>.</p>
</div><div class="panel"><p class="kicker">Not in the flat fee</p><h3>Costs and extras</h3>
<p>Transcripts, the filing fee and other court charges are <strong>extra</strong>. You pay them at cost, directly or through our office, with no markup.</p>{ADDON_TABLE}
<p class="note" style="margin-top:16px">Also not included unless agreed in writing: trial-court proceedings after remand, and new evidence or hearings.</p></div>
</div></section>
{CTA}'''
page("flat-fee-appeals.html","Flat-Fee Divorce Appeals in Connecticut | Pricing",
 "Fixed-price Connecticut divorce and custody appeals. One flat fee covers all briefs, motions and oral argument; transcripts and filing fees extra.",
 "Flat fees", ff, [fee_schema])

# ---------------- Process
proc = head("The process","How to appeal a divorce decision in Connecticut","A plain-language guide to family appeals in the Connecticut Appellate Court. It describes the usual path under the Practice Book; your deadlines may differ, so call before relying on it.") + f'''
<section class="band stone"><div class="wrap"><p class="kicker">Four stages</p><h2>From judgment to decision</h2>{steps_html}</div></section>
<section class="band"><div class="wrap split wide"><div>
<h2>What the Appellate Court will and will not do</h2>
<p>The Appellate Court does not retry the case or hear new witnesses. It reviews the record made at trial and asks whether the trial court made a legal error or abused its discretion.</p>
<div class="outcomes" style="grid-template-columns:repeat(2,minmax(0,1fr))">
<div><h3>Questions of law</h3><p>Reviewed fresh, with no deference: misreading a statute, applying the wrong legal test, or ignoring a mandatory factor.</p></div>
<div><h3>Findings of fact</h3><p>Overturned only if clearly erroneous, meaning no evidence supports them or the court is left with a firm conviction of a mistake.</p></div>
<div><h3>Financial orders</h3><p>Alimony, property division and fee awards are reviewed for abuse of discretion, with every reasonable presumption in favor of the trial court.</p></div>
<div><h3>Custody orders</h3><p>Reviewed for abuse of discretion, with great weight on the trial judge's chance to see the witnesses and the child's best interests.</p></div>
</div></div>
<div class="panel"><p class="kicker">Early decisions</p>
<p><strong>The deadline.</strong> Generally 20 days from notice of the judgment. Some motions, filed in time, create a new appeal period.</p>
<p><strong>Articulation.</strong> If the decision does not explain a ruling, a motion for articulation may be needed so the Appellate Court can review it.</p>
<p><strong>Stays.</strong> There is no automatic stay of periodic alimony, support, custody or visitation orders in family cases.</p>
<p><strong>Transcripts.</strong> Ordered promptly after filing; the brief deadline usually runs from their delivery.</p>
<p><strong>Settlement.</strong> Many family appeals go to a pre-argument conference, where a judge helps the parties try to resolve the appeal.</p></div>
</div><div class="wrap"><p class="note" style="margin-top:32px">Sources: Connecticut Practice Book, chapters 60 to 67 (rules of appellate procedure), including sections 61-11, 63-1, 63-4, 66-5 and 67-3.</p></div></section>
{CTA}'''
page("ct-divorce-appeal-process.html","How to Appeal a Divorce in Connecticut, Step by Step",
 "How Connecticut divorce and custody appeals work: the 20-day appeal period, stays of family orders, transcripts, briefs, standards of review and oral argument.",
 "The appeal process", proc)

# ---------------- For lawyers
fl = head("For family lawyers","Appellate counsel for Connecticut family lawyers","Your client needs an appeal, or needs to defend one. We handle the appeal for a flat fee. You keep the client relationship and any trial-court work.") + f'''
<section class="band"><div class="wrap split wide"><div>
<h2>How it works</h2>
<ul class="checks"><li>Call before the appeal period runs; we can turn around a flat-fee evaluation quickly</li>
<li>We file the appeal and handle the docketing, transcripts, briefs and argument</li>
<li>Post-judgment, modification and enforcement matters stay with you</li>
<li>We keep you copied on filings and coordinate with you on the record</li>
<li>The client knows the full appellate fee before committing</li></ul>
<p>Rich Rochlin is a family trial lawyer himself, so he understands the record you made and the judgment calls behind it.</p>
</div><div class="panel"><p class="kicker">Also available</p><h3>Help at trial, for the appeal</h3>
<p><strong>Preserving the record.</strong> Consultation on objections, offers of proof and requests for findings before or during trial.</p>
<p><strong>Post-judgment motions.</strong> Motions to reargue, for articulation and for stays, timed to protect the appeal.</p>
<p><strong>Second opinions.</strong> A candid view of whether an appeal is worth filing, for you or your client.</p>
<p class="note">Referral fees, where offered, comply with Rule 1.5(e) of the Connecticut Rules of Professional Conduct and require the client's written consent.</p></div>
</div></section>
{CTA}'''
page("for-lawyers.html","Appellate Counsel for Connecticut Family Lawyers",
 "Connecticut family lawyers: refer divorce and custody appeals for a flat fee and keep the client relationship. Appellate counsel from a family trial lawyer.",
 "For family lawyers", fl)

# ---------------- About
about = head("About","Rich Rochlin","Connecticut divorce trial lawyer. Flat-fee appellate counsel for family cases.") + f'''
<section class="band"><div class="wrap split wide"><div>
<p>Rich Rochlin has practiced law in Connecticut for 26 years. He began in large-firm practice at Bingham McCutchen and Dechert and became a partner at Shipman &amp; Goodwin. He then founded Rich Rochlin Law Group, where he handles contested divorce and custody cases, complex civil litigation and business disputes. His <a href="https://www.richrochlinlaw.com/attorneys/rich-rochlin/">full attorney biography</a> is on the firm's website.</p>
<p>His appellate practice grows out of that trial work. He has been appointed a special master by the Hartford Superior Court, Family Division, has taught continuing legal education programs for the Connecticut Bar Association, and served six years on the Middlesex judicial district grievance panel.</p>
<blockquote>A good appeal starts with an honest answer to one question: is there an error in this record that matters?</blockquote>
<p>He offers appeals at flat fees because he believes clients should know what an appeal will cost before they decide to take one, and because modern tools let a careful lawyer do excellent appellate work efficiently.</p>
</div><div>{PORTRAIT}
<div class="panel" style="margin-top:{'48px' if HAS_RICH else '0'}"><p class="kicker">Background</p>
<p><strong>Practice:</strong> 26 years; founder, Rich Rochlin Law Group, LLC; former partner, Shipman &amp; Goodwin LLP</p>
<p><strong>Best Lawyers:</strong> The Best Lawyers in America, 2027, Family Law</p>
<p><strong>Super Lawyers:</strong> Connecticut Super Lawyers, 2020 to 2026; Rising Stars, 2010 to 2015</p>
<p><strong>Court appointment:</strong> Special master, Hartford Superior Court, Family Division</p>
<p><strong>Service:</strong> Six years, Middlesex grievance panel</p>
<p><strong>Teaching:</strong> CLE programs for the Connecticut Bar Association</p>
</div></div></div></section>
{CTA}'''
page("about.html","About Rich Rochlin | CT Divorce and Appeals Lawyer",
 "Rich Rochlin, a Connecticut divorce trial lawyer with 26 years of practice, handles family appeals for a flat fee. Best Lawyers 2027, Family Law.",
 "About", about, [person_schema])

# ---------------- FAQ
faqp = head("FAQ","Connecticut divorce appeal questions, answered","Straight answers to what people ask after a family court decision goes against them, or when the other side appeals.") + f'''
<section class="band"><div class="wrap" style="max-width:920px">{faq_html(FAQ)}</div></section>
{CTA}'''
page("faq.html","Connecticut Divorce Appeal FAQ | Cost, Deadline, Odds",
 "Answers about Connecticut divorce and custody appeals: the 20-day deadline, flat fees, stays, what can be appealed and your chances on appeal.",
 "FAQ", faqp, [faq_schema])

# ---------------- Contact
contact = head("Contact","Request a flat-fee appeal evaluation",f"Call {PHONE}, or request a call back. Tell us the date of the decision so we can check your deadline.") + f'''
<section class="band"><div class="wrap split wide"><div>
<h2>Talk to Rich about your appeal</h2>
<p>Please do not send case details online. We will discuss them by phone, where the conversation is confidential.</p>
<p style="display:flex;flex-wrap:wrap;gap:14px;margin-top:28px"><a class="btn" href="tel:{PHONE_TEL}">Call {PHONE}</a><a class="btn line" href="https://intaker.com/richrochlin/main">Request a call back online</a></p>
<p class="note">The online request goes to the Rich Rochlin Law Group intake team. Share only your name, number and the date of the decision. Contacting this office does not create an attorney-client relationship.</p>
</div><div class="panel"><p class="kicker">Have these ready</p>
<ul class="checks"><li>The date you received notice of the decision</li><li>The written decision or judgment</li><li>The docket number</li><li>Whether any post-judgment motions were filed</li></ul></div></div>
<div class="wrap" style="margin-top:72px"><p class="kicker">Offices</p>{OFFICE_CARDS}</div></section>'''
page("contact.html","Contact a CT Divorce Appeals Lawyer | Evaluation",
 "Request a flat-fee evaluation of your Connecticut divorce, custody or family court decision. Call before the 20-day appeal period runs.",
 "Contact", contact)


# ---------------- Custody appeals
d="Appealing a Connecticut custody or parenting decision: the standard of review, relocation, stays and what a flat-fee custody appeal includes."
cu = head("Custody appeals","Appealing a custody decision in Connecticut","Custody and parenting orders are among the hardest family decisions to overturn, and among the most important. Here is how the Appellate Court reviews them, and when an appeal makes sense.") + f'''
<section class="band"><div class="wrap split wide"><div>
<h2>How the Appellate Court reviews custody orders</h2>
<p>Under General Statutes section 46b-56, the trial court decides custody and parenting time based on the best interests of the child, weighing the statutory factors. On appeal, the question is not whether the Appellate Court would have decided differently. It is whether the trial court abused its discretion, applied the wrong legal standard, or made findings that the evidence does not support.</p>
<p>The trial judge saw the parents, the guardian ad litem and the evaluators testify, so the Appellate Court gives great weight to the judge's assessment of credibility. Appeals that succeed usually point to a legal error: the wrong burden of proof, a statutory factor that was ignored, a relocation decision made without the analysis section 46b-56d requires, or a decision that rests on evidence that was not properly before the court.</p>
<h2 style="margin-top:48px">Issues we review in custody appeals</h2>
<ul class="checks"><li>Sole versus joint legal custody and final decision-making</li><li>Relocation of a child out of state under section 46b-56d</li><li>Parenting time schedules and restrictions on a parent</li><li>Reliance on a guardian ad litem or custody evaluation</li><li>Due process: notice, the right to present evidence, and findings</li><li>Post-judgment modification of custody</li></ul>
</div><div class="panel"><p class="kicker">Before you appeal</p><h3>What to know first</h3>
<p><strong>No automatic stay.</strong> Custody and visitation orders stay in effect during the appeal unless a court orders otherwise.</p>
<p><strong>20 days.</strong> The appeal period usually runs from notice of the decision. <a href="divorce-appeal-deadline.html">How the deadline works</a>.</p>
<p><strong>Modification may be faster.</strong> If circumstances have changed since trial, a motion to modify in the trial court can sometimes do more than an appeal. The firm explains <a href="https://www.richrochlinlaw.com/faqs/how-can-you-change-the-conditions-of-a-judgment-in-connecticut/">how to change the terms of a Connecticut judgment</a>.</p>
<p><strong>Flat fee.</strong> {FEES["app_std"]} for a standard record, including briefs, motions and oral argument. Transcripts and filing fees are extra. <a href="flat-fee-appeals.html">See all fees</a>.</p></div>
</div></section>
{RELATED("custody-appeals.html")}
{CTA}'''
page("custody-appeals.html","Connecticut Custody Appeals Lawyer | Flat Fee", d, "Custody appeals", cu, [article_schema("custody-appeals.html","Appealing a custody decision in Connecticut",d)])

# ---------------- Alimony and property
d="Appealing alimony, child support and property division orders in a Connecticut divorce: the statutory factors, the mosaic doctrine and flat-fee appeals."
ap = head("Alimony and property appeals","Appealing alimony and property division in Connecticut","Most divorce appeals are about money: how the marital estate was divided, how much alimony was ordered and for how long, and whether counsel fees were awarded. These orders get deference, but they must follow the statutes and the evidence.") + f'''
<section class="band"><div class="wrap split wide"><div>
<h2>What the trial court has to get right</h2>
<p>Property division is governed by General Statutes section 46b-81, alimony by section 46b-82, child support by the Child Support Guidelines, and counsel fees by section 46b-62. Each requires the court to consider specific factors and to base its orders on the evidence, including the parties' financial affidavits and any valuation testimony.</p>
<p>The Appellate Court reviews these orders for abuse of discretion, and makes every reasonable presumption in favor of the trial court. Appeals succeed where the court miscalculated income, valued an asset with no evidence to support the number, treated property as marital or separate in error, ordered alimony that is not modifiable or not time-limited without explaining why, or deviated from the child support guidelines without the required findings.</p>
<h2 style="margin-top:48px">The mosaic doctrine</h2>
<p>Connecticut courts treat the financial orders in a divorce as a mosaic: each piece depends on the others. When one financial order is reversed, the Appellate Court often sends all the financial orders back for a new hearing. That can help an appellant, and it is a real risk to consider before appealing a single order.</p>
</div><div class="panel"><p class="kicker">Common issues</p><h3>Financial orders we appeal and defend</h3>
<ul class="checks"><li>Business, pension and real estate valuations</li><li>Earning capacity and imputed income</li><li>Alimony amount, duration and modifiability</li><li>Classification of inherited or premarital property</li><li>Child support deviations and arrearages</li><li>Counsel fee awards</li><li>Post-judgment modification and contempt rulings</li></ul>
<p class="note" style="margin-top:16px">Flat fee for the whole appeal, including briefs, motions and argument. Transcripts and filing fees are extra. <a href="flat-fee-appeals.html">See the fees</a>.</p></div>
</div></section>
{RELATED("alimony-property-division-appeals.html")}
{CTA}'''
page("alimony-property-division-appeals.html","Alimony and Property Division Appeals in CT", d, "Alimony and property appeals", ap, [article_schema("alimony-property-division-appeals.html","Appealing alimony and property division in Connecticut",d)])

# ---------------- Deadline
d="A Connecticut divorce appeal is usually due in 20 days. When the clock starts, motions that restart it, extensions, stays and the deadlines after filing."
dl = head("The 20-day deadline","How long do you have to appeal a divorce in Connecticut?","Usually 20 days. Miss it and the right to appeal is usually lost. Here is how the clock works and what can change it. Do not rely on this page to calculate your own deadline: call.") + f'''
<section class="band"><div class="wrap split wide"><div>
<h2>The basic rule</h2>
<p>Under Practice Book section 63-1 (a), unless a statute sets a different period, an appeal must be filed within 20 days of the date notice of the judgment or decision is given. Section 63-1 (b) says when that day is: if the decision is announced in open court, the period starts that day; if notice is given only by mail or electronic delivery, it starts on the day the trial court clerk sent the notice to counsel of record, not the day you read it.</p>
<h2 style="margin-top:40px">Motions that can start a new appeal period</h2>
<p>If, within the appeal period, a party files a motion that would make the judgment ineffective if granted, such as a motion to reargue, to open or set aside the judgment, or for a new trial, a new 20-day appeal period generally begins when notice of the decision on that motion is given (section 63-1 (c)). The original period keeps running, and the appeal may be filed in either one (section 63-1 (a)). A motion that seeks only clarification or articulation of the decision, rather than a change to it, does not start a new period. A motion to waive fees or appoint counsel starts a new period only for the party who filed it. The rules have exceptions and timing traps, which is why the deadline should be calculated by a lawyer.</p>
<h2 style="margin-top:40px">Extensions</h2>
<p>Under Practice Book section 66-1 (a), a motion to extend the time to appeal is filed with the trial court clerk, and the judge who tried the case may grant it, but not for more than 20 days past the end of the appeal period. If the motion was filed at least ten days before the deadline and is denied, the party has at least ten days from notice of the denial to file the appeal. Do not count on an extension: file the motion early or file the appeal.</p>
<h2 style="margin-top:40px">Stays during the appeal</h2>
<p>Filing an appeal usually stays enforcement of a judgment, but Practice Book section 61-11 (c) provides that in family matters there is no automatic stay of orders for periodic alimony, support, custody or visitation, orders for exclusive possession of the home, or relief-from-abuse and civil protection orders. Several of the automatic orders entered at the start of a divorce under section 25-5 (b) also stay in effect during the appeal. Those orders remain in effect unless the court orders otherwise, and any party may move to terminate or impose a stay.</p>
<h2 style="margin-top:40px">After the appeal is filed: the next deadlines</h2>
<p>Filing the appeal starts a second set of deadlines. The main ones for the appellant are:</p>
<ul>
<li><strong>Generally within 10 days:</strong> a preliminary statement of the issues, a designation of the documents for the clerk appendix, a transcript order confirmation (or a certificate that no transcript is needed) and a docketing statement (section 63-4 (a)). This is the general rule, and it has exceptions: for example, when a party applies for a waiver of fees, costs and security or for appointed counsel, the transcript order is subject to sections 63-6 and 63-7 (see section 63-8 (a)). For appeals under the rules effective January 1, 2027, the docketing statement must also list people and entities with an interest in the case that could raise a question about a judge's disqualification.</li>
<li><strong>The brief:</strong> under section 67-3A, both now and under the version effective January 1, 2027, an electronically filed appellant's brief is limited to 13,500 words unless the court orders otherwise. It is due, with any party appendix, 45 days after the delivery date of the appellant's initial transcript order or 45 days after the clerk appendix is sent to the parties, whichever is later. If no transcript is required, or the appellant received the transcript before filing the appeal, the brief is due 45 days after the clerk appendix is sent. Amendments to the transcript order do not change the brief's due date. The 35-page limit in section 67-3 applies only to paper briefs from filers who are excluded or exempt from electronic filing. Starting January 1, 2027, any appellee who supports the appellant's position must file on or before the appellant's brief is due, and the list of trial court exhibits referenced in a brief no longer counts toward the word limit.</li>
<li><strong>Preargument conference:</strong> most family appeals are eligible if all parties want one. It does not pause the briefing deadlines (section 63-10).</li>
<li><strong>Articulation and rectification:</strong> a motion asking the trial judge to explain the decision, or to correct the record, is filed with the appellate clerk, generally at least 10 days before the appellant's brief is due (section 66-5). Under the amendment effective January 1, 2027, the rule states that these motions are for matters pending in the Supreme Court or Appellate Court.</li>
</ul>
<p>For what our fee covers, see <a href="flat-fee-appeals.html">flat-fee appeals</a>. Your written fee agreement controls.</p>
<h2 style="margin-top:40px">Sources</h2>
<p class="note">Connecticut Practice Book, official 2026 edition, published by the Connecticut Judicial Branch: <a href="https://www.jud.ct.gov/Publications/PracticeBook/PB.pdf#page=471">section 63-1, time to appeal</a>; <a href="https://www.jud.ct.gov/Publications/PracticeBook/PB.pdf#page=481">section 66-1, extension of time</a>; <a href="https://www.jud.ct.gov/Publications/PracticeBook/PB.pdf#page=461">section 61-11, stays</a>; <a href="https://www.jud.ct.gov/Publications/PracticeBook/PB.pdf#page=473">section 63-4, papers due after filing</a>; <a href="https://www.jud.ct.gov/Publications/PracticeBook/PB.pdf#page=476">section 63-8, ordering transcripts</a>; <a href="https://www.jud.ct.gov/Publications/PracticeBook/PB.pdf#page=490">section 67-3A, electronic briefs</a>; <a href="https://www.jud.ct.gov/Publications/PracticeBook/PB.pdf#page=489">section 67-3, paper briefs</a>; <a href="https://www.jud.ct.gov/Publications/PracticeBook/PB.pdf#page=476">section 63-10, preargument conferences</a>; <a href="https://www.jud.ct.gov/Publications/PracticeBook/PB.pdf#page=483">section 66-5, articulation and rectification</a>. Also checked against the <a href="https://www.jud.ct.gov/LegalResources/Docs/LJDocs/Misc/2026/29/pblj_8803.pdf">amendments to the Rules of Appellate Procedure effective January 1, 2027</a> (Connecticut Law Journal, July 14, 2026), which change sections 63-4, 66-5 and 67-3A as noted above (section 67-3A is on pages 21 and 22). Where this page does not mention a 2027 change, the rule it describes is the same before and after January 1, 2027. Last checked December 19, 2026. This page is general information, not advice about your case: deadlines turn on the docket entries and motions in your file, so have a lawyer calculate yours.</p>
</div><div class="panel"><p class="kicker">Got a decision?</p><h3>Do these today</h3>
<ul class="checks"><li>Write down the date notice of the decision was issued</li><li>Get a copy of the full written decision</li><li>Do not let a post-judgment motion run past the deadline</li><li>Call for a flat-fee evaluation, {FEES["eval"]}, credited toward the appeal</li></ul>
<p style="margin-top:20px"><a class="btn" href="tel:{PHONE_TEL}">Call {PHONE}</a></p></div>
</div></section>
{RELATED("divorce-appeal-deadline.html")}
{CTA}'''
page("divorce-appeal-deadline.html","Deadline to Appeal a Divorce in Connecticut (20 Days)", d, "The 20-day deadline", dl, [article_schema("divorce-appeal-deadline.html","How long do you have to appeal a divorce in Connecticut?",d)])

# ---------------- Landing page: just lost a divorce trial
# Compares the options after a loss and gets the reader on the phone. Deadline detail stays on
# divorce-appeal-deadline.html and fee detail on flat-fee-appeals.html; link to them rather than repeating them here.
PB = "https://www.jud.ct.gov/Publications/PracticeBook/PB.pdf#page="
OPTIONS = [
 ("Appeal","Ask the Connecticut Appellate Court to review the decision for legal error, findings the evidence does not support, or an abuse of discretion.","Usually 20 days from the date notice of the decision is given.","Practice Book 63-1 (a)"),
 ("Ask the same judge to reconsider","A motion to reargue points the trial judge to something the decision missed or got wrong.","File it within the appeal period. A timely motion that seeks to change the judgment generally starts a new 20 days once it is decided.","Practice Book 11-11 and 63-1 (c)"),
 ("Ask to open the judgment","A motion to open asks the trial court to set the judgment aside. It needs a real reason, not just disagreement with the result.","Generally four months from the date notice was sent. Filed after the appeal period, it does not start a new period to appeal the original decision.","Practice Book 17-4 (a) and 63-1 (c)"),
 ("Modify the orders later","If circumstances change substantially, the court may be able to change alimony or child support, unless the judgment rules it out. Custody and parenting orders can also be modified. The property division cannot be modified this way.","No 20-day limit, but it does not correct a mistake in the original decision.","General Statutes 46b-56 and 46b-86"),
]
options_html = '<ul class="paths">' + "".join(f'<li{" class=\"main\"" if i==0 else ""}><h3>{a}</h3><p>{b}</p><p class="when">{c}<span class="cite">{d}</span></p></li>' for i,(a,b,c,d) in enumerate(OPTIONS)) + '</ul>'
LP_FAQ = [
 ("The judge believed my ex and not me. Can I appeal that?","That alone is rarely enough. The trial judge decides who is believable, and the Appellate Court sets aside findings of fact only when they are clearly erroneous (Practice Book 60-5). A stronger appeal points to a legal mistake, or to a finding with no evidence behind it."),
 ("Do I have to follow the orders while I decide?","Generally yes. In Connecticut family cases there is no automatic stay of orders for periodic alimony, support, custody or visitation, even after an appeal is filed. You can ask the court for a stay (Practice Book 61-11 (c))."),
 ("I have new evidence. Can the Appellate Court look at it?","Generally no. An appeal is decided on the record made in the trial court, and the court does not have to consider a claim that was not raised there (Practice Book 60-5). New evidence may point to a different motion, so mention it when you call."),
 ("It has already been more than 20 days. Is it too late?","It may be, but call right away. A motion filed in time may have started a new appeal period, and the trial judge can extend the time to appeal by up to 20 days in some cases (Practice Book 63-1 (c) and 66-1 (a))."),
]
CALLBACK = "https://intaker.com/richrochlin/main"
lt = f'''<section class="lp-hero"><div class="wrap"><div>
<h1>Just lost your Connecticut divorce trial?</h1>
<p class="lead">You may be able to appeal, but the time to decide is short. Rich Rochlin is a Connecticut divorce trial lawyer who handles appeals for a flat fee. He will tell you honestly whether yours is worth filing.</p>
<div class="lp-act"><a class="btn" href="tel:{PHONE_TEL}">Call {PHONE}</a><a class="btn line" href="{CALLBACK}">Request a call back</a></div>
<p class="note">Please do not send case details online. Have the date of your decision ready.</p>
</div><div class="lp-clock"><b>20</b><p class="unit">days to appeal, in most cases</p><p>The time starts the day the decision is announced in court. If notice comes only by mail or electronically, it starts the day the clerk sent it to counsel of record, not the day you read it.</p><p><a href="{PB}471">Practice Book 63-1</a>. Do not calculate your own deadline from this page. Call.</p></div>
</div></section>
<section class="band"><div class="wrap">
<h2>What you can do now</h2>
<p class="lead">An appeal is one of four options in Connecticut, and it is not always the best one.</p>
{options_html}
<p style="margin-top:28px">For the exceptions and the deadlines after filing, read <a class="more" href="divorce-appeal-deadline.html">how the 20-day deadline works</a>.</p>
</div></section>
<section class="band stone"><div class="wrap split">
<div><h2>Is it worth appealing?</h2>
<p>An appeal is not a second trial. The Appellate Court looks for mistakes in the decision. These are worth a closer look:</p>
<ul class="checks"><li>The judge used the wrong legal test or skipped a required step</li><li>A number in the decision has no evidence behind it</li><li>An asset was counted, valued or left out in error</li><li>You were not given a fair chance to present your case</li></ul>
<p>Sometimes the honest answer is not to appeal. It is better to hear that before you spend the money.</p></div>
<div><h2>Start with an evaluation: {FEES["eval"]}</h2>
<p>Rich reviews your decision and the record and gives you a written assessment of the issues and your odds. If you hire us for the appeal, the {FEES["eval"]} is credited toward the flat fee.</p>
<p><a class="more" href="flat-fee-appeals.html">See all the flat fees</a></p>
<h3 style="margin-top:32px">Have these ready when you call</h3>
<ul class="checks"><li>The date you got the decision, and how it reached you</li><li>The written decision, if there is one</li><li>Your docket number</li><li>Any motions filed since the decision</li></ul>
<p class="note">Your written fee agreement controls. Court costs and transcripts are separate.</p></div>
</div></section>
<section class="band"><div class="wrap split center">
<div>{PORTRAIT}</div>
<div><h2>A divorce trial lawyer will read your decision.</h2>
<p>Rich Rochlin has practiced in Connecticut for 26 years and tries contested divorce and custody cases himself. He knows what a family judge has to find and where a trial record tends to have gaps.</p>
<p>You can call him even if another lawyer handled your trial.</p>
<p><a class="btn" href="tel:{PHONE_TEL}">Call {PHONE}</a></p></div>
</div></section>
<section class="band stone"><div class="wrap" style="max-width:920px">
<h2>Questions people ask first</h2>
{faq_html(LP_FAQ)}
<p class="note" style="margin-top:40px">Sources: Connecticut Practice Book, official 2026 edition: <a href="{PB}471">section 63-1</a>, <a href="{PB}481">section 66-1</a>, <a href="{PB}462">section 61-11</a>, <a href="{PB}454">section 60-5</a>, <a href="{PB}222">section 11-11</a>, <a href="{PB}267">section 17-4</a>; <a href="https://www.cga.ct.gov/current/pub/chap_815j.htm">Connecticut General Statutes sections 46b-56 and 46b-86</a>. Also checked against the <a href="https://www.jud.ct.gov/LegalResources/Docs/LJDocs/Misc/2026/29/pblj_8803.pdf">appellate</a> and <a href="https://www.jud.ct.gov/legalresources/Docs/LJDocs/Misc/2026/26/pblj_8752.pdf">Superior Court</a> rule amendments effective January 1, 2027, which do not change the sections cited here. Last checked December 25, 2026. This page is general information, not legal advice about your case.</p>
</div></section>'''
page("lost-divorce-trial.html","Lost Your Connecticut Divorce Trial? Your Options Now",
 "Lost your divorce trial in Connecticut? Compare an appeal, a motion to reargue, a motion to open and a later modification, and call before time runs out.",
 "Lost your divorce trial", lt, landing=True)

# ---------------- 404
nf = head("Page not found","That page is not here","The page may have moved. Try one of these instead.") + f'''
<section class="band"><div class="wrap"><ul class="checks" style="max-width:560px">{"".join(f'<li><a href="{h}">{t}</a></li>' for h,t in NAV)}</ul></div></section>'''
page("404.html","Page not found | Rich Rochlin","The page you were looking for could not be found.","Page not found", nf)

urls = [DOMAIN+"/"] + [DOMAIN+"/"+h for h,_ in NAV[1:]+LANDING]
open(os.path.join(OUT,"sitemap.xml"),"w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"".join(f"  <url><loc>{u}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>\n" for u in urls)+"</urlset>\n")
open(os.path.join(OUT,"robots.txt"),"w").write(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
open(os.path.join(OUT,"CNAME"),"w").write("www.ctdivorceappeals.com\n")
print("ok")
