import json, os, sys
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
       ("ct-divorce-appeal-process.html","The appeal process"),("for-lawyers.html","For family lawyers"),
       ("about.html","About"),("faq.html","FAQ"),("contact.html","Contact")]

import hashlib
CSSV = hashlib.md5(open(os.path.join(OUT,'style.css'),'rb').read()).hexdigest()[:8]
FOOTNAV = NAV[1:]
TOPNAV = [("flat-fee-appeals.html","Flat Fees"),("ct-divorce-appeal-process.html","The Process"),("for-lawyers.html","For Lawyers"),("about.html","About"),("faq.html","FAQ")]
def page(fn, title, desc, h1crumb, body, schema=None):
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
    html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{DOMAIN}/img/hero.jpg">
<meta name="robots" content="index,follow">
<meta name="theme-color" content="#0e1b2c">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css?v={CSSV}">
{ldtags}
</head>
<body>
<header class="top" id="top"><div class="wrap">
<a class="brand" href="index.html"><b>{NAME}</b><small>Connecticut Divorce Appeals</small></a>
<nav class="main" id="mainnav" aria-label="Main">{nav}<a class="navcta" href="contact.html">Consultation</a></nav>
<a class="phone" href="tel:{PHONE_TEL}"><small>20-day deadline? Call</small>{PHONE}</a>
<button class="menu" aria-expanded="false" aria-controls="mainnav" aria-label="Menu"><i></i><i></i><i></i></button>
</div></header>
<main>
{body}
</main>
<footer><div class="wrap">
<div><b class="f">{NAME}</b><p>Flat-fee divorce and family appeals in the Connecticut Appellate and Supreme Courts.</p><p>{FIRM}<br><a href="https://www.richrochlinlaw.com/" style="display:inline">richrochlinlaw.com</a></p></div>
<div><h4>Practice</h4>{"".join(f'<a href="{h}">{t}</a>' for h,t in FOOTNAV[:3])}</div>
<div><h4>Firm</h4>{"".join(f'<a href="{h}">{t}</a>' for h,t in FOOTNAV[3:])}<a href="tel:{PHONE_TEL}">{PHONE}</a></div>
<div><h4>Offices</h4>{offices}</div>
<p class="legal">Attorney advertising. This website is general information about Connecticut family appeals and is not legal advice. Appeal deadlines are short and strict; do not rely on this site to calculate yours. Contacting this office does not create an attorney-client relationship. Flat fees are set in a written agreement after review of your case; court filing fees and transcript costs are separate. Prior results do not guarantee a similar outcome. Best Lawyers and Super Lawyers recognitions are awarded by those organizations; see their websites for selection methodology.</p>
</div></footer>
<script>(()=>{{const h=document.getElementById('top'),b=h.querySelector('.menu');b.addEventListener('click',()=>{{const o=h.classList.toggle('open');b.setAttribute('aria-expanded',o)}});}})();</script>
</body>
</html>'''
    open(os.path.join(OUT, fn), "w").write(html)

def head(kicker, h1, lead):
    return f'<section class="pagehead"><div class="wrap">{{CRUMBS}}<p class="kicker">{kicker}</p><h1>{h1}</h1><p class="lead">{lead}</p></div></section>'


# ======================= Divorce appeals content =======================
FEES = {"eval":"$1,500","app_std":"$15,000","app_cx":"$20,000","ae_std":"$12,500","ae_cx":"$17,500"}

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
org_schema = {"@context":"https://schema.org","@type":"LegalService","name":"Connecticut Divorce Appeals | "+FIRM,"url":DOMAIN+"/","telephone":PHONE_TEL,
  "areaServed":{"@type":"State","name":"Connecticut"},
  "description":"Flat-fee appeals of Connecticut divorce, custody, alimony and family court decisions in the Appellate Court and Supreme Court.",
  "knowsAbout":["Divorce appeals","Family law appeals","Custody appeals","Alimony appeals","Connecticut Appellate Court","Appellate briefs"],
  "priceRange":"Flat fee","founder":{"@type":"Person","name":NAME},"parentOrganization":{"@type":"LegalService","name":FIRM,"url":"https://www.richrochlinlaw.com/"},"address":ADDR}
person_schema = {"@context":"https://schema.org","@type":"Person","name":NAME,"jobTitle":"Attorney","worksFor":{"@type":"LegalService","name":FIRM,"url":"https://www.richrochlinlaw.com/"},"sameAs":["https://www.richrochlinlaw.com/attorneys/rich-rochlin/"],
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
EXTRA = [("Appellate Court filing fee","at cost"),("Transcripts from the court reporter","at cost"),("Other court charges, such as copies of exhibits","at cost"),("Petition for certification to the Connecticut Supreme Court","$5,000 flat"),("Supreme Court appeal after certification","Quoted separately")]
ADDON_TABLE = '<table class="addons">' + "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a,b in EXTRA) + '</table>'
INCL_HTML = '<ul class="checks">' + "".join(f"<li>{x}</li>" for x in INCLUDED) + '</ul>'

# ---------------- Home
cards = [
 ("flat-fee-appeals.html","Appeals from divorce judgments","Property division, alimony, child support and counsel fee awards, appealed or defended for one flat fee."),
 ("flat-fee-appeals.html","Custody and parenting appeals","Custody, relocation and parenting plan decisions, where the standard of review is demanding and the stakes are highest."),
 ("flat-fee-appeals.html","Post-judgment appeals","Modification, contempt and motion to open decisions, often decided on shorter records and suited to a fixed fee."),
 ("ct-divorce-appeal-process.html","Stays and emergency motions","Many family orders take effect during an appeal. We advise on seeking, opposing or terminating a stay."),
 ("flat-fee-appeals.html","Defending your judgment","Your former spouse appealed. A flat-fee appellee brief protects the result you won at trial."),
 ("for-lawyers.html","Appellate counsel for family lawyers","We take the appeal for a flat fee; you keep the client relationship and the trial-level work."),
]
services = '<div class="services">' + "".join(f'<article><span class="n">{i+1:02d}</span><h3><a href="{h}">{t}</a></h3><p>{d}</p></article>' for i,(h,t,d) in enumerate(cards)) + '</div>'
meet_left = PORTRAIT or '<div class="panel"><p><strong>26 years</strong> in practice</p></div>'

home = f'''<section class="hero"><div class="wrap">
<p class="kicker">Connecticut divorce and family appeals</p>
<h1>Appeal your divorce decision for a flat fee you know up front.</h1>
<p class="lead">Rich Rochlin is a Connecticut divorce trial lawyer who handles family appeals in the Appellate and Supreme Courts for a fixed price. You know the full legal fee before you decide whether to appeal.</p>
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
page("index.html","Connecticut Divorce Appeals Lawyer | Flat-Fee Family Appeals | Rich Rochlin",
 "Flat-fee appeals of Connecticut divorce, custody and alimony decisions. A divorce trial lawyer handles your Appellate Court appeal for a fixed fee you know up front.",
 "Home", home, [org_schema])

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
</div><div class="panel"><p class="kicker">Not in the flat fee</p><h3>Costs and extras</h3>
<p>Transcripts, the filing fee and other court charges are <strong>extra</strong>. You pay them at cost, directly or through our office, with no markup.</p>{ADDON_TABLE}
<p class="note" style="margin-top:16px">Also not included unless agreed in writing: trial-court proceedings after remand, and new evidence or hearings.</p></div>
</div></section>
{CTA}'''
page("flat-fee-appeals.html","Flat-Fee Divorce Appeals in Connecticut | Fixed-Price Family Appeals",
 "Fixed-price Connecticut divorce, custody and alimony appeals: one flat fee covers all briefing, motions and oral argument; transcripts and filing fees extra. Fees set in writing up front.",
 "Flat fees", ff)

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
page("ct-divorce-appeal-process.html","How to Appeal a Divorce in Connecticut | Deadlines, Stays and Standards",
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
page("for-lawyers.html","Appellate Counsel for Connecticut Family Lawyers | Flat-Fee Divorce Appeals",
 "Connecticut family lawyers: refer divorce and custody appeals for a flat fee and keep the client relationship. Appellate counsel from a family trial lawyer.",
 "For family lawyers", fl)

# ---------------- About
about = head("About","Rich Rochlin","Connecticut divorce trial lawyer. Flat-fee appellate counsel for family cases.") + f'''
<section class="band"><div class="wrap split wide"><div>
<p>Rich Rochlin has practiced law in Connecticut for 26 years. He began in large-firm practice at Bingham McCutchen and Dechert and became a partner at Shipman &amp; Goodwin. He then founded Rich Rochlin Law Group, where he handles contested divorce and custody cases, complex civil litigation and business disputes.</p>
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
page("about.html","About Rich Rochlin | Connecticut Divorce Trial and Appellate Lawyer",
 "Rich Rochlin is a Connecticut divorce trial lawyer with 26 years of practice who handles family appeals for a flat fee. Best Lawyers 2027, Family Law; Super Lawyers 2020 to 2026.",
 "About", about, [person_schema])

# ---------------- FAQ
faqp = head("FAQ","Connecticut divorce appeal questions, answered","Straight answers to what people ask after a family court decision goes against them, or when the other side appeals.") + f'''
<section class="band"><div class="wrap" style="max-width:920px">{faq_html(FAQ)}</div></section>
{CTA}'''
page("faq.html","Connecticut Divorce Appeal FAQ | Deadlines, Costs and Chances",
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
page("contact.html","Contact a Connecticut Divorce Appeals Lawyer | Flat-Fee Evaluation",
 "Request a flat-fee evaluation of your Connecticut divorce, custody or family court decision. Call before the 20-day appeal period runs.",
 "Contact", contact)

urls = [DOMAIN+"/"] + [DOMAIN+"/"+h for h,_ in NAV[1:]]
open(os.path.join(OUT,"sitemap.xml"),"w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"".join(f"  <url><loc>{u}</loc></url>\n" for u in urls)+"</urlset>\n")
open(os.path.join(OUT,"robots.txt"),"w").write(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
open(os.path.join(OUT,"CNAME"),"w").write("www.ctdivorceappeals.com\n")
print("ok")
