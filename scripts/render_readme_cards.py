#!/usr/bin/env python3
"""Render self-contained GitHub profile SVG cards. Python standard library only."""
import json, html, urllib.request, urllib.error
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
CARDS = ROOT / 'cards'; DATA = ROOT / 'data' / 'contributions.json'
W=880; PAPER='#f3f3f1'; PAPER_DEEP='#e2e2de'; INK='#111111'; SOFT='#3a3a3c'; MUTED='#6e6e73'; RULE='#dcdcd7'
TECH='#2f55ff'; STUDIO='#ef3b2d'; LEARN='#ffc81a'; GREEN=['#ebedf0','#116329','#2da44e','#40c463','#9be9a8']
USER='Mukuldubey07427'; NAME='Mukul'; LAST='Dubey'; ROLE='DATA & BI ANALYST'
BIO=['B.Tech ECE student building a career in data and business intelligence.','Turning raw data into clear insights with SQL, Python, Excel and Power BI.']
REPOS=[
 ('Student-Performance-Analysis','SQL and Python analysis of student performance data.','SQL',TECH),
 ('fingerprint-attendance-system','Fingerprint-based attendance system using embedded electronics.','C++',STUDIO),
 ('Noise-Removal-from-a-Communication-Signal','Digital signal processing project for communication signal noise removal.','MATLAB',LEARN),
 ('python-eda-project','Exploratory data analysis using Python and data visualization.','Python',TECH),
 ('delhi-metro-ride-data-analysis','Delhi Metro ride demand analysis using Python and PostgreSQL.','Python',STUDIO),
 ('VoltRelay-Energy-Data-Analytics','Energy data analytics project focused on insights and reporting.','Python',LEARN),
]

def esc(s): return html.escape(str(s), quote=True)
def write(name, body, width=W, height=240):
    style=f'''<style>@keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:translateY(0)}}}}@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}@keyframes grow{{from{{transform:scaleY(.1)}}to{{transform:scaleY(1)}}}}@keyframes pop{{0%{{transform:scale(.92);opacity:0}}100%{{transform:scale(1);opacity:1}}}}@keyframes tilein{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:translateY(0)}}}}@keyframes slidein{{from{{opacity:0;transform:translateX(-12px)}}to{{opacity:1;transform:translateX(0)}}}}@keyframes sheen{{0%{{stop-color:{TECH}}}50%{{stop-color:#8d9fff}}100%{{stop-color:{TECH}}}}}@keyframes ring{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}.rise{{animation:rise .8s ease both}}.fade{{animation:fade 1s ease both}}.tile{{animation:tilein .7s ease both}}.mono{{font-family:'Geist Mono',ui-monospace,monospace}}.serif{{font-family:Georgia,'Times New Roman',serif}}.sans{{font-family:Arial,Helvetica,sans-serif}}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'''
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}"><defs><linearGradient id="shine"><stop offset="0" stop-color="{TECH}"/><stop offset=".5" stop-color="#9aaaff"/><stop offset="1" stop-color="{TECH}"/></linearGradient></defs>{style}<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="14" fill="{PAPER}" stroke="{RULE}"/>{body}</svg>'''
    (CARDS/name).write_text(svg, encoding='utf-8')

def get_stats(repo):
    url=f'https://api.github.com/repos/{USER}/{repo}'
    req=urllib.request.Request(url,headers={'User-Agent':'Mukul-Profile-README'})
    try:
        with urllib.request.urlopen(req,timeout=2) as r: return json.loads(r.read()).get('stargazers_count',0)
    except Exception: return None

def main():
    CARDS.mkdir(exist_ok=True)
    # Contribution data may not exist until the scraper succeeds.
    try: d=json.loads(DATA.read_text())
    except Exception: d={'total_contributions':0,'active_days':0,'avg_per_active_day':0,'current_streak':{'length':0},'longest_streak':{'length':0},'best_day':{'date':'â€”','count':0},'monthly':{},'days':[]}
    # Hero with a temporary abstract ASCII portrait. Replace portrait-art.txt after user photo is supplied.
    portrait_path=ROOT/'portrait-art.txt'
    if portrait_path.exists(): art=portrait_path.read_text().splitlines()[:28]
    else: art=['       .-=========-.','     .Â´  .:::::.   `.','    /   :::::::::   \\','   |   ::  :::  ::   |','   |   ::  :::  ::   |','    \\   :::::::::   /','     `.  `:::::Â´  .Â´','       `-=======-Â´','        /|  |\\','       /_|__|_\\','         /  \\','        /____\\']
    art_svg=''.join(f'<text x="665" y="{55+i*6.5}" font-size="6.4" fill="{SOFT}" class="mono">{esc(line)}</text>' for i,line in enumerate(art))
    hero=f'''<rect x="30" y="28" width="10" height="10" rx="5" fill="#2da44e"><animate attributeName="opacity" values=".35;1;.35" dur="2s" repeatCount="indefinite"/></rect><text x="49" y="37" class="mono" font-size="12" letter-spacing="2" fill="{MUTED}">{esc(ROLE)}</text><text x="48" y="111" class="serif" font-size="66" fill="{INK}">{NAME}</text><text x="48" y="174" class="serif" font-size="66" font-style="italic" fill="url(#shine)">{LAST}.</text><text x="50" y="207" class="sans" font-size="15" fill="{SOFT}">{esc(BIO[0])}</text><text x="50" y="230" class="sans" font-size="15" fill="{SOFT}">{esc(BIO[1])}</text><text x="50" y="273" class="mono" font-size="12" fill="{TECH}">github.com/{USER} â†—</text><path d="M620 24V292" stroke="{RULE}"/>{art_svg}<text x="640" y="286" class="mono" font-size="9" fill="{MUTED}">PORTRAIT // PHOTO ASCII</text>'''
    write('hero.svg',hero,880,320)
    # Heatmap grid, last 53 weeks.
    days=d.get('days',[]); days=days[-371:]
    while len(days)%7: days.insert(0,{'count':0,'date':'','level':0})
    cells=[]
    for i,x in enumerate(days):
        col=i//7; row=i%7; n=x.get('count',0); level=x.get('level',0)
        # invert density: sparse activity is darkest; heavier activity is lighter.
        shade=GREEN[0] if n==0 else GREEN[1] if n<=1 else GREEN[2] if n<=3 else GREEN[3] if n<=6 else GREEN[4]
        cells.append(f'<rect x="{45+col*14}" y="{95+row*14}" width="10" height="10" rx="2" fill="{shade}"/>')
    total=d.get('total_contributions',0); streak=d.get('current_streak',{}).get('length',0); longest=d.get('longest_streak',{}).get('length',0)
    heat=f'''<text x="35" y="43" class="serif" font-size="30" fill="{INK}">Every day, in green</text><rect x="700" y="22" width="145" height="28" rx="14" fill="{PAPER_DEEP}"/><text x="772" y="40" text-anchor="middle" class="mono" font-size="10" fill="{MUTED}">AUTO-UPDATED</text><text x="35" y="69" class="sans" font-size="12" fill="{MUTED}">{total:,} contributions in the last year Â· darker = fewer, lighter = more</text>{''.join(cells)}<text x="35" y="225" class="serif" font-size="26" fill="{INK}">{streak if streak else longest} days</text><text x="35" y="246" class="mono" font-size="10" fill="{MUTED}">{'CURRENT STREAK' if streak else 'LONGEST STREAK'}</text><text x="310" y="235" class="serif" font-size="22" fill="{INK}">{d.get('active_days',0)} active days</text><text x="700" y="244" class="mono" font-size="10" fill="{MUTED}">LESS</text>'''+''.join(f'<rect x="740" y="232" width="12" height="12" rx="2" fill="{c}"/>' for c in GREEN)+f'<text x="820" y="244" class="mono" font-size="10" fill="{MUTED}">MORE</text>'
    write('heatmap.svg',heat,880,275)
    # Activity chart.
    monthly=d.get('monthly',{}); keys=sorted(monthly)[-12:]; vals=[monthly[k] for k in keys]; peak=max(vals) if vals else 1
    bars=''.join(f'<rect x="{55+i*48}" y="{185-(v/peak*105 if peak else 0):.1f}" width="25" height="{(v/peak*105 if peak else 0):.1f}" rx="4" fill="{TECH if v==peak and v else PAPER_DEEP}"/><text x="{67+i*48}" y="202" text-anchor="middle" class="mono" font-size="8" fill="{MUTED}">{esc(k[5:])}</text>' for i,(k,v) in enumerate(zip(keys,vals)))
    act=f'''<text x="35" y="36" class="mono" font-size="11" letter-spacing="1.5" fill="{MUTED}">THE LAST 12 MONTHS ON GITHUB</text><text x="35" y="88" class="serif" font-size="48" fill="{INK}">{total:,}</text><text x="38" y="109" class="sans" font-size="12" fill="{MUTED}">total contributions</text><path d="M35 185H625" stroke="{RULE}"/>{bars}<path d="M665 25V215" stroke="{RULE}"/><text x="695" y="55" class="mono" font-size="10" fill="{MUTED}">CURRENT STREAK</text><text x="695" y="85" class="serif" font-size="30" fill="{INK}">{streak} days</text><text x="695" y="125" class="mono" font-size="10" fill="{MUTED}">ACTIVE DAYS</text><text x="695" y="155" class="serif" font-size="30" fill="{INK}">{d.get('active_days',0)}</text><text x="695" y="190" class="mono" font-size="10" fill="{MUTED}">BUSIEST DAY</text><text x="695" y="211" class="sans" font-size="12" fill="{SOFT}">{esc(d.get('best_day',{}).get('date','â€”'))}</text>'''
    write('activity.svg',act,880,240)
    # Three equal-width cards; 12px gutters baked into each viewBox.
    tiles=[('build.svg','PROJECTS','06+','projects','A growing portfolio of practical analytics and engineering work.',TECH,'#ffffff'),('brand.svg','TOOLKIT','SQL','first','SQL, Python, Excel and Power BI for data analysis.',STUDIO,'#ffffff'),('learn.svg','GRADUATION','2028','target','B.Tech in Electronics & Communication Engineering.',LEARN,INK)]
    for fn,label,num,word,blurb,color,ink in tiles:
        body=f'<rect x="1" y="1" width="{W-2}" height="158" rx="14" fill="{color}"/><text x="30" y="35" class="mono" font-size="11" letter-spacing="1.4" fill="{ink}" opacity=".8">{label}</text><text x="30" y="105" class="serif" font-size="52" fill="{ink}">{num}</text><text x="{min(240,50+len(num)*28)}" y="105" class="serif" font-size="20" font-style="italic" fill="{ink}">{word}</text><text x="30" y="135" class="sans" font-size="12" fill="{ink}">{esc(blurb)}</text>'
        write(fn,body,880,160)
    for fn,label in [('title-coding-dark.svg','What Iâ€™m coding'),('title-coding-light.svg','What Iâ€™m coding')]:
        # Same neutral surface; theme-aware switch is provided by README picture.
        write(fn,f'<text x="8" y="43" class="serif" font-size="34" fill="{INK}">{label}</text><path d="M8 59H872" stroke="{RULE}"/>',880,75)
    for repo,desc,lang,accent in REPOS:
        stars=get_stats(repo)
        star_text='Stars: unavailable' if stars is None else f'STARS  {stars}'
        body=f'<rect x="1" y="1" width="878" height="178" rx="14" fill="{PAPER}" stroke="{RULE}"/><rect x="1" y="1" width="7" height="178" rx="3" fill="{accent}"/><text x="30" y="43" class="serif" font-size="24" fill="{INK}">{esc(repo)}</text><text x="30" y="78" class="sans" font-size="13" fill="{SOFT}">{esc(desc)}</text><text x="30" y="139" class="mono" font-size="11" fill="{accent}">{esc(lang.upper())}</text><text x="835" y="139" text-anchor="end" class="mono" font-size="10" fill="{MUTED}">{star_text}</text><text x="30" y="161" class="mono" font-size="10" fill="{MUTED}">github.com/{USER}/{esc(repo)} â†—</text>'
        write(f'repo-{repo.lower()}.svg',body,880,180)
    print(f'Generated {len(list(CARDS.glob("*.svg")))} SVG cards in {CARDS}')

if __name__=='__main__': main()

