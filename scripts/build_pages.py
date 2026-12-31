#!/usr/bin/env python3
"""Builds the town pages (/areas/...), service pages (/services/...), /thank-you/ and sitemap.xml, and puts the call back form
into index.html. The words are all in this file: change them here, then run `python3 scripts/build_pages.py` and commit the result.

Bluebell is not registered with the Care Quality Commission, so no page may offer personal care (help with washing, dressing,
using the toilet, eating or drinking, or prompting and supervising those).
"""
import json, os, re
from html import escape as esc

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SITE = "https://www.bluebellhomecalls.co.uk"
APP = "https://app.bluebellhomecalls.co.uk/website-enquiry"
PHONE = '<a href="tel:+441625267227">01625 267 227</a>'
HOSPICE = ('East Cheshire Hospice dementia support', 'Groups and courses for people living with dementia and the family who look after them, with sessions in {}. Ring <a href="tel:+441625666990">01625 666 990</a> or see <a href="https://www.eastcheshirehospice.org.uk/" rel="noopener" target="_blank">their website</a>.')

SERVICES = {
 "companionship": dict(name="Companionship", icon="☕", title="Companionship visits for older people in Macclesfield",
  desc="Friendly companionship visits at home in Macclesfield and east Cheshire: a chat, a hobby, a trip out or company to an appointment. No contract.",
  lead="A regular, friendly visit from someone who gets to know you. Stay in with a brew and a chat, or get out and do something you enjoy.",
  does=["Conversation, card games, crafts, music and favourite programmes","Trips out for a coffee, a garden centre or a walk","Company to hospital, GP and other appointments","Getting to clubs, church and family occasions","A hand with phones and tablets, so you can see the grandchildren on a video call"],
  sections=[("Who it's for","<p>Companionship suits anyone who spends more time alone than they'd like. That might be after losing a partner, after giving up driving, or because family live too far away to pop in.</p><p>It also helps families. If you ring Mum every night and worry about the gaps in between, a regular visit gives you both something to talk about.</p>"),
   ("How visits work","<p>We start with a conversation about what you enjoy and what a good week looks like. Then we aim to send the same Personal Assistant each time, so there's a familiar face at the door.</p><p>If you're happy for them to, family can see visit notes in our free app.</p>")],
  faq=[("Can visits be one-off?","Yes. You can have a regular day each week, or ask for company on a particular day, such as a hospital appointment."),("Can my Personal Assistant drive me?","Yes. Our Personal Assistants have their own cars and take clients out to shops, appointments and cafés.")]),
 "home-help": dict(name="Home help", icon="🏡", title="Home help in Macclesfield and east Cheshire",
  desc="Home help in Macclesfield and nearby: shopping, cooking, cleaning, laundry, ironing and light gardening from a small family-run team. No contract.",
  lead="Practical help with the jobs that have become harder to keep on top of, from someone you know and trust to have in your home.",
  does=["Food shopping, with you or for you","Preparing meals and tidying up afterwards","Tidying, cleaning, washing clothes and ironing","Light gardening","Help with TVs, phones, computers and wi-fi"],
  sections=[("More than a cleaner","<p>A visit is time with a person as well as a list of jobs. There's time for a chat while the kettle boils, and if something doesn't seem right we'll tell the family member you've chosen.</p>"),
   ("You decide what gets done","<p>Have the same jobs done every week, or keep a list and hand it over at the door. Either is fine, and you can change it whenever you like.</p><p>There's no contract. If you need to cancel a visit, it's free with 48 hours' notice.</p>")],
  faq=[("Do I need to be at home?","Tell us what suits you. Stay in for the company, or leave us to get on with things while you're out."),("Can you help after a hospital stay?","Yes, with things like shopping, meals and laundry while you get back on your feet. If you also need help with washing or dressing, you'd need a registered care provider for that part.")]),
 "dementia-support": dict(name="Dementia support", icon="🌿", title="Dementia support at home in Macclesfield",
  desc="Patient, familiar company at home for people living with dementia in Macclesfield and east Cheshire, and a proper break for families.",
  lead="Patient, unhurried company from a familiar face, for people living with dementia and the family around them.",
  does=["The same Personal Assistant wherever possible","Music, photographs, hobbies and conversation at their pace","Walks, cafés and local dementia-friendly groups","Help with shopping, meals and keeping the house in order","Notes after each visit that authorised family can read in our app"],
  sections=[("Why a familiar face matters","<p>New people and changes of routine can be unsettling when you're living with dementia. We keep to the same person and the same times as far as we can, and we take the time to learn what makes a good day.</p><p>Before the first visit we'll ask about their life: the job they did, the music they love, how they take their tea, and what's best avoided.</p>"),
   ("Looking after you as well","<p>If you're caring for a husband, wife or parent, a visit can be your time to rest, see friends or get to your own appointments. See our page on <a href=\"/services/respite-care/\">respite care</a>.</p><p>You may also be entitled to a free carer's assessment. <a href=\"https://www.cheshireeast.gov.uk/livewell/looking-after-someone/carers-of-adults/carers-assessment.aspx\" target=\"_blank\" rel=\"noopener\">Cheshire East Council explains how to ask for one</a>.</p>")],
  faq=[("What if they don't want a stranger in the house?","That's understandable. We can start with a short visit while you're there, introduced as a friend popping in for a cup of tea, and build up from that."),("What happens as their needs change?","We'll be honest with you. If they come to need help with washing, dressing or other personal care, we'll say so early, so you can arrange a registered care provider for that part.")]),
 "respite-care": dict(name="Respite care", icon="🌸", title="Respite care at home in Macclesfield and east Cheshire",
  desc="Respite care at home in Macclesfield and east Cheshire. Regular visits, one-off cover and overnight stays, so family carers can take a proper break. Call 01625 267 227.",
  lead="Time off for you, and good company for the person you look after, in their own home. We can visit while you're away, or stay overnight.",
  does=["Regular visits, or cover for a particular day","Company, activities and trips out while you're away","Overnight stays, so you can have a few days off","Meals prepared and light jobs done around the house","A check on how they are, and an update to you afterwards","Short-notice visits when something comes up"],
  sections=[("When families use it","<p>You could book the same afternoon every week, so there's always a break to look forward to. Or ring us for a wedding, a hospital appointment of your own, or simply a day off.</p><p>You don't need to be at breaking point to ask. A few hours every week can be easier to arrange than one long break a year.</p>"),
   ("Overnight stays","<p>Holiday booked, a wedding to go to, or just ready for a few days off? We can visit your loved one at home while you're away, or we could stay overnight. We'll be there for company, meals and help around the house, and you'll get an update in our free family app after every visit.</p><p>Call <a href=\"tel:+441625267227\">01625 267 227</a> for a friendly chat about dates.</p>"),
   ("Planning the first visit","<p>We'd like to meet you both first. You can show us where things are, tell us what they enjoy, and write down who to ring. If it helps, stay for the start of the first visit and slip out once everyone is settled.</p>")],
  faq=[("Is respite care free?","Our visits are paid for privately. Some family carers can get help from the council after a carer's assessment. In our area this is done by the Cheshire East Carers Hub on <a href=\"tel:+443003030208\">0300 303 0208</a>."),("Can you help with washing and dressing while I'm away?","No. That's personal care, and it needs a provider registered with the Care Quality Commission. If they need it while you're out, we can fit our visit around the registered provider's.")]),
 "emergency-call-out": dict(name="Emergency call-out", icon="🌙", title="24/7 non-medical call-out in Macclesfield",
  desc="Can't get to a relative in Macclesfield or east Cheshire? Our 24/7 non-medical call-out can check on them, day or night. Call 01625 267 227.",
  lead="When you can't get there yourself, someone local can. A non-medical visit at any hour, or simply a check that a loved one is all right.",
  does=["A check on someone who isn't answering the phone","Company and reassurance when they're anxious or upset","Stepping in when a family carer is suddenly unavailable","Urgent shopping or an errand that can't wait","A call to you afterwards to say how things are"],
  sections=[("Call 999 first if someone is hurt or ill","<p>We're not a medical service. If someone has fallen and may be injured, has chest pain, is struggling to breathe or shows signs of a stroke, call <b>999</b>. For urgent medical advice, call <b>111</b>.</p>"),
   ("If you live a long way away","<p>It's worth speaking to us before you ever need a call-out, so we already know the address, how to get in and who to contact.</p>")],
  faq=[("How do I ask for a call-out?","Ring 01625 267 227 at any time. Please don't use the call back form for something urgent."),("How quickly can you be there?","It depends on where our team is and the time of day. We'll tell you honestly when you ring, so you can decide what's best.")]),
}

TOWNS = {
 "macclesfield": dict(name="Macclesfield", lead="We're a Macclesfield family business, based on Prestbury Road. Our Personal Assistants visit people at home all over the town.",
  local="<p>Macclesfield is home for us, so we know the practical things: which car park is closest to the clinic at Macclesfield District General, when the market makes the town centre busy, and where to find a bench in West Park.</p><p>Visits here are often a mix. We might do the shopping and the ironing, then walk along the canal or go for a coffee in town.</p>",
  places=[("Coffee, company and music","The Music Café at the Hope Centre is on Tuesday afternoons, and the Sunshine Social Club has live entertainment at Broken Cross Club on the second Friday of the month."),
   (HOSPICE[0],HOSPICE[1].format("Macclesfield")),("Tytherington Golden Memories","A group for people living with dementia, on the first Tuesday morning of the month at Tytherington Family Worship Church.")]),
 "bollington": dict(name="Bollington", lead="Companionship and practical help at home in Bollington, from a small team a few miles down the road in Macclesfield.",
  local="<p>Bollington has a lot going for it if you can get about: the canal, the Middlewood Way and plenty of friendly cafés. Its hills and terraces are harder work once your knees or your confidence start to go.</p><p>That's where a regular visit helps. We can carry the shopping up the steps, drive you to an appointment in Macclesfield, or take you along the flat stretch of the Middlewood Way on a dry day.</p>",
  places=[("Coffee and chat for people living with dementia","Meets at Bollington Library on Palmerston Street on Wednesdays at 2pm. Families and carers are welcome too."),
   ("The Bridgend Centre","A community centre in the middle of Bollington, with activities for local people."),("MHA Communities Cheshire East","Lunch clubs, social groups and outings for people aged 55 and over, including in Bollington.")]),
 "prestbury": dict(name="Prestbury", lead="Our office is on Prestbury Road, so the village is one of the closest places we visit. Discreet, dependable help from people you'll get to know.",
  local="<p>If you've lived in the same house for decades, you probably want to stay there. Often it's the house and garden that become the difficulty. A few hours of help each week with the cleaning, ironing, meals and lighter gardening can make the difference.</p><p>We're also happy to provide company for a walk by the Bollin, lunch in the village or a trip into Macclesfield or Wilmslow.</p>",
  places=[("Prestbury Library","In the Reading Room, open on Tuesdays and on Friday mornings, with large print books and help for reading groups."),
   (HOSPICE[0],HOSPICE[1].format("Macclesfield, Wilmslow and Poynton")),("Groups in Macclesfield and Bollington","Both are a short drive away, and we can take you and stay with you. See our <a href=\"/areas/macclesfield/\">Macclesfield</a> and <a href=\"/areas/bollington/\">Bollington</a> pages.")]),
 "alderley-edge": dict(name="Alderley Edge", lead="Friendly, reliable help at home in Alderley Edge, with the same Personal Assistant wherever possible.",
  local="<p>You might have a parent in Alderley Edge who is managing well but spends too much time alone. A visit once or twice a week gives them company and gives you a second pair of eyes.</p><p>We can go with them to the shops on London Road, drive them to appointments, or keep on top of the house so the weekend is for seeing each other and not for chores.</p>",
  places=[("Alderley Edge Library","At 44a London Road. Its reading group meets on the last Wednesday of the month at 11.30am."),
   ("Alderley Edge Luncheon Club","A long-running club for a meal and company. Ask at the library or the parish council for details."),("Dementia café in Wilmslow","The In Together café is the next town along. Details are on our <a href=\"/areas/wilmslow/\">Wilmslow page</a>.")]),
 "wilmslow": dict(name="Wilmslow", lead="Companionship, home help and respite visits in Wilmslow, without a long contract or a different face every week.",
  local="<p>A visit can fill the gap between seeing family: a proper lunch in the middle of the week, a lift to the GP, or a walk round The Carrs with someone to talk to.</p><p>If you work, or commute to Manchester, we can cover the hours when you can't be there. You'll be able to read how the visit went in our free app before you get home.</p>",
  places=[("In Together dementia café","For people living with dementia and those who care for them, on Monday afternoons at Wilmslow Methodist Church on Water Lane. Places must be booked: ring the church office on <a href=\"tel:+441625528892\">01625 528 892</a>."),
   (HOSPICE[0],HOSPICE[1].format("Wilmslow"))]),
 "congleton": dict(name="Congleton", lead="Practical help and good company at home in Congleton, for a few hours a week or a one-off visit.",
  local="<p>Congleton has plenty going on for older people. The hard part is often getting there. We can drive you, come in with you and bring you home again.</p><p>On quieter days we can help with the shopping and housework, or go for a stroll in Congleton Park or round Astbury Mere.</p>",
  places=[("Time Out Group","For people with early-stage dementia and their carers, on Thursdays at Bromley Farm Community Centre, with a hot lunch. There is a charge."),
   ("Dementia café and singing in Astbury","East Cheshire Hospice runs a dementia café, a singing group and seated exercise on Friday afternoons at Astbury Village Hall. Ring <a href=\"tel:+441625666990\">01625 666 990</a>."),
   ("Exercise to Music","Gentle exercise on Wednesday mornings at St John's Community Centre on Buxton Old Road, with a chair if you'd like one.")]),
 "poynton": dict(name="Poynton", lead="Help at home in Poynton from a small Cheshire team, whether that's a weekly clean and a chat or a break for a family carer.",
  local="<p>Poynton has worked hard to be a dementia-friendly town, and there are good local groups if you have someone to go with. We can be that someone.</p><p>We also help with the everyday things: shopping on Park Lane, meals, laundry, and lifts to appointments in Macclesfield or Stockport.</p>",
  places=[("Poynton Golden Memories","Singing, games, crafts and lunch for people living with dementia and their carers, on alternate Wednesdays at Poynton Civic Hall. There is a charge."),
   ("Living Well","A friendly drop-in open to everyone, on alternate Tuesday afternoons at St George's Church Hall."),
   ("Poynton's dementia guide","The town council publishes a <a href=\"https://www.poyntontowncouncil.gov.uk/Dementia_Friendly_Town_35282.aspx\" target=\"_blank\" rel=\"noopener\">guide to local groups and support</a>.")]),
}

def opts(items, picked=""):
    return "".join(f'<option{" selected" if i == picked else ""}>{esc(i)}</option>' for i in items)

def form(town="", service="", heading="h2"):
    return f'''<div class="cb" id="callback">
  <form class="cbform" method="post" action="{APP}">
    <{heading}>Request a call back</{heading}>
    <p class="cbin">Leave your number and we'll ring you. No obligation.</p>
    <p class="err" role="alert" hidden></p>
    <label>Your name<input name="name" autocomplete="name" maxlength="80" required></label>
    <label>Phone number<input name="phone" type="tel" autocomplete="tel" maxlength="30" required></label>
    <div class="pair">
      <label>Town <small>(optional)</small><select name="town"><option value="">Choose</option>{opts([t["name"] for t in TOWNS.values()] + ["Somewhere else"], town)}</select></label>
      <label>Best time to ring <small>(optional)</small><select name="time"><option value="">Any time</option>{opts(["Morning", "Afternoon", "Evening"])}</select></label>
      <label>Help with <small>(optional)</small><select name="help"><option value="">Choose</option>{opts([s["name"] for k, s in SERVICES.items() if k != "emergency-call-out"] + ["Not sure yet"], service)}</select></label>
      <label>How did you find us? <small>(optional)</small><select name="heard"><option value="">Choose</option>{opts(["Google", "Facebook or Instagram", "Friend or family", "GP or other professional", "Leaflet or magazine", "Other"])}</select></label>
    </div>
    <div class="hp" aria-hidden="true"><label>Leave this empty<input name="website" tabindex="-1" autocomplete="off"></label></div>
    <input type="hidden" name="page" value="">
    <button class="btn">Request a call back</button>
    <p class="small">We use these details only to ring you about your enquiry. See our <a href="/#privacy">privacy page</a>. Need someone urgently? Call {PHONE}.</p>
  </form>
</div>'''

def shell(path, title, desc, main, active="", index=True, ld=None):
    nav = "".join(f'<a href="/#{h}"{" class=on" if h == active else ""}>{l}</a>' for h, l in [("home","Home"),("services","Services"),("respite","Respite"),("areas","Areas"),("gallery","Gallery"),("testimonials","Reviews"),("jobs","Jobs"),("contact","Contact")])
    head = f'<link rel="canonical" href="{SITE}{path}">' if index else '<meta name="robots" content="noindex">'
    if index:
        head += f'\n<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{SITE}{path}"><meta property="og:image" content="{SITE}/img/about.jpg">'
    if ld:
        head += '\n<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
    return f'''<!DOCTYPE html>
<!-- Built by scripts/build_pages.py. Change the words there, not here. -->
<html lang="en-GB"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | Bluebell Home Calls</title>
<meta name="description" content="{esc(desc)}">
{head}
<link rel="icon" type="image/png" href="/img/icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/site.css"><link rel="stylesheet" href="/css/callback.css">
</head><body>
<header><div class="wrap bar">
  <a class="brand" href="/"><span class="logo"></span><span><b>Bluebell Home Calls</b><small>Macclesfield</small></span></a>
  <nav class="main" id="nav" aria-label="Main">{nav}</nav>
  <a class="signin" href="https://app.bluebellhomecalls.co.uk" target="_blank" rel="noopener"><span class="cl">Client&nbsp;</span>sign in</a>
  <button class="burger" id="burger" aria-label="Menu" aria-expanded="false"><i></i><i></i><i></i></button>
</div></header>
<main>
{main}
</main>
<footer><div class="wrap"><span style="display:flex;align-items:center;gap:10px"><span class="logo" style="width:22px;height:30px"></span>© 2026 Bluebell Home Calls · 141 Prestbury Road, Macclesfield SK10 3DF</span><span><a href="https://app.bluebellhomecalls.co.uk" target="_blank" rel="noopener" style="color:var(--indigo);font-weight:600">Client sign in</a> · <a href="/#privacy" style="text-decoration:underline">Privacy and cookies</a> · <button type="button" class="ckopen" style="background:none;border:0;padding:0;font:inherit;color:inherit;text-decoration:underline;cursor:pointer">Cookie choices</button></span></div></footer>
<div id="cookie" role="dialog" aria-live="polite" aria-label="Cookie choices" hidden><div class="ckin"><div><b>Can you help a small family business?</b><p>We'd like to use Google Analytics cookies to count visits and see which pages people find useful. They're only set if you accept. <a href="/#privacy" style="text-decoration:underline">Privacy and cookies</a></p></div><div class="ckbtn"><button type="button" id="ckno">No, reject</button><button type="button" id="ckok">Yes, accept</button></div></div></div>
<script src="/js/page.js"></script><script src="/js/callback.js"></script><script src="/js/whatsapp.js"></script>
</body></html>
'''

def crumbs_ld(parent, anchor, name, path, extra):
    business = {"@type": "LocalBusiness", "@id": SITE + "/#business", "name": "Bluebell Home Calls", "url": SITE + "/", "telephone": "+441625267227", "image": SITE + "/img/about.jpg",
                "address": {"@type": "PostalAddress", "streetAddress": "141 Prestbury Road", "addressLocality": "Macclesfield", "addressRegion": "Cheshire", "postalCode": "SK10 3DF", "addressCountry": "GB"}}
    return {"@context": "https://schema.org", "@graph": [business, {"@type": "Service", "provider": {"@id": SITE + "/#business"}, **extra},
            {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": name, "item": SITE + path}]}]}

def top(parent, anchor, h1, lead, f):
    return f'''<div class="split"><div class="wrap">
  <p class="crumbs"><a href="/">Home</a> / <a href="/#{anchor}">{parent}</a> / {h1[1]}</p>
  <div><h1>{h1[0]}</h1><p class="lead">{lead}</p>
    <div class="cta"><a class="btn" href="tel:+441625267227">📞 Call 01625 267 227</a><a class="btn ghost" href="https://wa.me/447306386686" target="_blank" rel="noopener">💬 WhatsApp</a></div>
    <div class="chips"><span>Enhanced DBS checked</span><span>Fully insured</span><span>No contracts</span></div></div>
  {f}
</div></div>'''

LIMITS = '''<div class="box"><h2>What we don't do</h2><p>We don't provide medical or personal care, such as help with washing, dressing or using the toilet. For that you need a provider registered with the Care Quality Commission, and you can <a href="https://www.cqc.org.uk/" target="_blank" rel="noopener">search for one on its website</a>. You can have both.</p></div>'''

def service_page(slug, s):
    path = f"/services/{slug}/"
    does = "".join(f"<li>{esc(d)}</li>" for d in s["does"])
    secs = "".join(f"<h2>{esc(h)}</h2>{b}" for h, b in s["sections"])
    faq = "".join(f"<h3>{esc(q)}</h3><p>{a}</p>" for q, a in s["faq"])
    towns = "".join(f'<a href="/areas/{k}/">{t["name"]}</a>' for k, t in TOWNS.items())
    others = "".join(f'<a href="/services/{k}/">{o["name"]}</a>' for k, o in SERVICES.items() if k != slug)
    urgent = slug == "emergency-call-out"
    main = top("Services", "services", (esc(s["title"]), s["name"]), esc(s["lead"]), form(service="" if urgent else s["name"])) + f'''
<div class="body">
<section class="sec"><div class="wrap two"><div>{secs}</div><div class="card"><div class="ic" style="background:#EEF1FC">{s["icon"]}</div><h3>What we can help with</h3><ul>{does}</ul></div></div></section>
<section class="sec"><div class="wrap two"><div class="faq"><h2>Questions people ask</h2>{faq}</div>{LIMITS}</div></section>
<section class="sec"><div class="wrap"><h2>Where we visit</h2><div class="links">{towns}</div><h2 style="margin-top:44px">Our other services</h2><div class="links">{others}</div></div></section>
</div>'''
    return path, shell(path, s["title"], s["desc"], main, "services", ld=crumbs_ld("Services", "services", s["name"], path, {"name": s["name"], "description": s["desc"], "areaServed": [t["name"] for t in TOWNS.values()]}))

def town_page(slug, t):
    path, n = f"/areas/{slug}/", t["name"]
    desc = f"Home help, companionship, dementia support and respite visits in {n} from a small family-run team. No contracts. Call 01625 267 227."
    tiles = "".join(f'<a class="tile" href="/services/{k}/" style="text-decoration:none;color:inherit"><div class="n">{s["icon"]}</div><h3>{s["name"]}</h3><p>{esc(s["does"][0])}. {esc(s["does"][1])}.</p></a>' for k, s in SERVICES.items())
    places = "".join(f"<li><b>{esc(h)}</b>{b}</li>" for h, b in t["places"])
    near = "".join(f'<a href="/areas/{k}/">{o["name"]}</a>' for k, o in TOWNS.items() if k != slug)
    main = top("Areas", "areas", (f"Home help and companionship in {n}", n), esc(t["lead"]), form(town=n)) + f'''
<div class="body">
<section class="sec"><div class="wrap two"><div><h2>Help that suits life in {n}</h2>{t["local"]}</div><div class="pic" role="img" aria-label="An older woman and a younger woman smiling at each other"></div></div></section>
<section class="sec"><div class="wrap"><h2>What we can help with</h2><div class="tiles" style="margin-top:24px">{tiles}</div></div></section>
<section class="sec"><div class="wrap two"><div><h2>Groups and places near {n}</h2><p>We don't run these, but we can take you and keep you company. Times change, so check with the organiser before you go.</p></div><ul class="places">{places}</ul></div></section>
<section class="sec"><div class="wrap two">{LIMITS}<div><h2>We also visit</h2><div class="links">{near}</div><p style="margin-top:22px">Not sure if we cover your street or village? Ring {PHONE} and we'll tell you.</p></div></div></section>
</div>'''
    title = f"Home help and companionship in {n}"
    return path, shell(path, title, desc, main, "areas", ld=crumbs_ld("Areas", "areas", n, path, {"name": title, "description": desc, "areaServed": n}))

def write(path, text):
    f = os.path.join(ROOT, path.strip("/"), "index.html") if path.endswith("/") else os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, "w", encoding="utf-8").write(text)

pages = [service_page(k, s) for k, s in SERVICES.items()] + [town_page(k, t) for k, t in TOWNS.items()]
for p, text in pages:
    write(p, text)
write("/thank-you/", shell("/thank-you/", "Thank you", "We'll ring you back.", f'<div class="pagehead"><div class="wrap"><h1>Thank you. We’ll ring you back.</h1><p class="sub">If you’d rather not wait, call us on <a href="tel:+441625267227"><b>01625 267 227</b></a>.</p><p style="margin-top:26px"><a class="btn" href="/">Back to the home page</a></p></div></div>', index=False))
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{p}</loc></url>\n" for p in ["/"] + [p for p, _ in pages]) + "</urlset>\n")

# Short addresses for posts and profiles. Each one goes straight to the home page with tags that tell Google Analytics where
# the visit came from. "social" keeps free posts apart from the paid Facebook ads, which use "paid_social".
SHORT = {
    "fb": ("facebook", "social", "page_posts"),
    "fbgroup": ("facebook", "social", "group_posts"),
    "fbpage": ("facebook", "social", "page_profile"),
    "ig": ("instagram", "social", "profile"),
}
for slug, (source, medium, campaign) in SHORT.items():
    to = f"/?utm_source={source}&utm_medium={medium}&utm_campaign={campaign}"
    write(f"/{slug}/", f'''<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bluebell Home Calls</title>
<meta name="robots" content="noindex">
<meta property="og:title" content="Bluebell Home Calls | Home help and companionship in Macclesfield">
<meta property="og:description" content="Friendly, dependable home help and companionship in Macclesfield and Cheshire, from a small family-run team. Call 01625 267 227.">
<meta property="og:image" content="{SITE}/img/about.jpg">
<script>location.replace("{to}")</script>
<noscript><meta http-equiv="refresh" content="0;url={esc(to)}"></noscript>
</head><body><p><a href="{esc(to)}">Go to the Bluebell Home Calls website</a></p></body></html>
''')

# The same form on the home page's Contact section, between its two markers.
home = os.path.join(ROOT, "index.html")
s = open(home, encoding="utf-8").read()
s, n = re.subn(r"(<!-- CALLBACK FORM -->).*?(<!-- /CALLBACK FORM -->)", lambda m: m[1] + "\n" + form() + "\n" + m[2], s, flags=re.S)
if n != 1:
    raise SystemExit("index.html has lost its CALLBACK FORM markers")
open(home, "w", encoding="utf-8").write(s)
print(len(pages), "pages built")
