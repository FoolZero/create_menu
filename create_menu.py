from pathlib import Path
from html import escape, unescape
from collections import OrderedDict
import csv, re

ROOT=Path(__file__).resolve().parent
SITE=ROOT/'site'
GROUPS=('DIV','ZIM','RPT','ZAB','Overige pagina\'s')
ICONS={'event log':'📋','sql':'🗄️','beheer':'🛠️','abs/envoy':'🧭','serving beheer':'⚙️','dataviewer':'📊'}
STYLE='''*{box-sizing:border-box}body{margin:0;display:flex;min-height:100vh;background:#f3f6fa;color:#1d2b3f;font:16px Arial,sans-serif}aside{width:240px;flex-shrink:0;background:#152a43;color:#fff;padding:12px 8px;display:flex;flex-direction:column;min-height:100vh}aside h2{font-size:19px;margin:4px 8px 12px}.home-link{color:white;text-decoration:none}.sidebar-footer{margin-top:auto;padding:22px 8px 8px;color:#afc3db;font-size:12px;line-height:1.7}.group{font-size:13px;letter-spacing:.5px;color:#a9c9eb;padding:6px 8px;margin:7px 0 2px;font-weight:700;cursor:pointer;list-style:none}.group::-webkit-details-marker{display:none}.group:before{content:'▸';margin-right:9px}.category[open]>.group:before{content:'▾'}nav a{display:block;color:#ecf3fc;text-decoration:none;padding:5px 10px;border-radius:5px;overflow-wrap:anywhere}nav a:hover,nav a:focus-visible{background:#355374}nav a.active{background:#1675d1;color:white}main{flex:1;min-width:0;padding:32px}article{max-width:1000px;background:white;border-radius:12px;padding:28px;box-shadow:0 3px 12px #0001}h1{margin-top:0}.links{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:18px;margin-top:24px}.link{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;min-height:160px;padding:20px;border:1px solid #dbe4ee;border-radius:14px;text-decoration:none;color:#0867b4;text-align:center}.link:hover{background:#eef6ff}.icon{font-size:46px}.label{font-size:18px;font-weight:700}.shortcut-group{margin:28px 0 12px;padding-bottom:8px;border-bottom:1px solid #dbe4ee;color:#1a456e;font-size:19px}.shortcut-list{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:9px 16px}.shortcut-list a{display:block;padding:10px 13px;background:#f5f9fe;border:1px solid #dbe4ee;border-radius:8px;color:#0867b4;text-decoration:none;overflow-wrap:anywhere}td,th{padding:9px;border-bottom:1px solid #dbe4ee;text-align:left}@media(max-width:600px){aside{width:135px}main{padding:12px}article{padding:16px}}'''
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return [{k.strip().lower():(v or '').strip() for k,v in r.items() if k} for r in csv.DictReader(f,skipinitialspace=True)]
def page(title,nav,body):
    return f'<!doctype html><html lang="nl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title><style>{STYLE}</style></head><body><aside><h2><a class="home-link" href="index.html">LSP Testers Menu</a></h2><nav>{nav}</nav><footer class="sidebar-footer">Version 3.0<br>(c) 2026 DXC Technology</footer></aside><main><article>{body}</article></main></body></html>'
def card(label,url,icon):
    return f'<a class="link" href="{escape(url,quote=True)}" target="_blank" rel="noopener noreferrer"><span class="icon" aria-hidden="true">{icon}</span><span class="label">{escape(label)}</span></a>'
def main():
    envs=[]
    for r in rows(ROOT/'environments.csv'):
        c,n,a=r['category'].upper(),r['name'],r['address']
        if c not in ('DIV','ZIM','RPT','ZAB'):raise ValueError('Onbekende categorie '+c)
        envs.append((c,n,a,c+'_'+re.sub('[^A-Za-z0-9_-]+','_',n).strip('_')+'.html'))
    exts=rows(ROOT/'zim_extensie.csv')
    extras=[]
    for p in sorted(ROOT.glob('_*.csv'),key=lambda p:p.name.casefold()):
        name=p.stem[1:]
        if name:extras.append((name,'Extra_'+re.sub('[^A-Za-z0-9_-]+','_',name)+'.html',p))
    SITE.mkdir(exist_ok=True)
    for p in SITE.glob('*.html'):p.unlink()
    def menu(active=None):
        out=[]
        for g in GROUPS:
            members=([(n,f) for c,n,a,f in envs if c==g]+([('BSN 11-proef','DIV_BSN_11_proef.html'),('Password Reset','DIV_Password.html')] if g=='DIV' else [])) if g!="Overige pagina's" else [(n,f) for n,f,p in extras]
            if not members:continue
            opened=' open' if any(f==active for n,f in members) else ''
            out.append(f'<details class="category"{opened}><summary class="group">{escape(g)}</summary>')
            for n,f in members:
                selected=' class="active" aria-current="page"' if f==active else ''
                out.append(f'<a href="{escape(f,quote=True)}"{selected}>{escape(n)}</a>')
            out.append('</details>')
        return ''.join(out)
    for c,n,a,f in envs:
        cards=[]
        if c=='DIV':cards=[card('Open '+n,'https://'+a,'🎫' if n.lower()=='jira' else '📊' if n.lower()=='kibana' else '🔗')]
        else:
            for r in exts:
                scope,label=r['scope'].upper(),r['name']
                if scope not in ('','ALL',c,n.upper()):continue
                if scope==n.upper() and c!='RPT':continue
                if label.lower()=='abs/envoy' and c!='ZIM':continue
                if scope in ('','ALL',c) and any(x['name'].casefold()==label.casefold() and x['scope'].upper()==n.upper() for x in exts):continue
                if scope in ('','ALL') and any(x['name'].casefold()==label.casefold() and x['scope'].upper()==c for x in exts):continue
                url='http://'+a.rstrip('/')+'/'+unescape(unescape(r['path'])).lstrip('/')
                cards.append(card(label,url,ICONS.get(label.casefold(),'🔗')))
        body=f'<h1>{escape(n)}</h1><p>Categorie: {c} | Server: {escape(a)}</p><div class="links">'+''.join(cards)+'</div>'
        (SITE/f).write_text(page(n,menu(f),body),encoding='utf-8')
    # Browser-only 11-proef. Eight digits: calculate check digit; nine digits: validate.
    bsn='''<h1>BSN 11-proef</h1><p>Controleer negen cijfers of bereken het controlecijfer bij acht cijfers. Alleen rekenkundige controle.</p><form id="form"><label for="bsn">BSN (8 of 9 cijfers)</label><br><input id="bsn" inputmode="numeric" autocomplete="off" maxlength="9" required pattern="[0-9]{8,9}" style="padding:10px;margin:10px 0;font:inherit"><button style="padding:10px">Controleer</button><button type="reset" style="padding:10px">Wissen</button></form><p id="result" role="status" aria-live="polite"></p><p>De invoer blijft in de browser.</p><script>const f=document.getElementById('form'),i=document.getElementById('bsn'),o=document.getElementById('result');f.addEventListener('submit',e=>{e.preventDefault();const v=i.value;if(!/^[0-9]{8,9}$/.test(v)){o.textContent='Voer 8 of 9 cijfers in.';return}const d=v.split('').map(Number);let s=0;for(let j=0;j<8;j++)s+=d[j]*(9-j);if(v.length===8){let n=s%11;o.textContent=n===10?'Geen 11-proef aanvulling mogelijk.':'Controlecijfer: '+n+'. Volledig nummer: '+v+n;}else{o.textContent=(s-d[8])%11===0?'Geldig volgens de 11-proef.':'Ongeldig volgens de 11-proef.'}});f.addEventListener('reset',()=>o.textContent='');</script>'''
    (SITE/'DIV_BSN_11_proef.html').write_text(page('BSN 11-proef',menu('DIV_BSN_11_proef.html'),bsn),encoding='utf-8')
    pwd=[r for r in exts if r['scope'].upper()=='DIV' and r['name'].lower()=='password reset']
    if len(pwd)!=1:raise ValueError('Een DIV Password Reset-regel vereist in zim_extensie.csv')
    path=unescape(unescape(pwd[0]['path']))
    body='<h1>Password Reset</h1><p>Links naar Password Reset per omgeving.</p>'
    for c in ('ZIM','ZAB','RPT'):
        body+=f'<h2>{c}</h2><table><tr><th>Omgeving</th><th>Link</th></tr>'
        for cat,n,a,f in envs:
            if cat==c:
                url='http://'+a.rstrip('/')+'/'+path.lstrip('/')
                body+=f'<tr><td>{escape(n)}</td><td><a href="{escape(url,quote=True)}" target="_blank" rel="noopener noreferrer">Password Reset openen</a></td></tr>'
        body+='</table>'
    (SITE/'DIV_Password.html').write_text(page('Password Reset',menu('DIV_Password.html'),body),encoding='utf-8')
    for n,f,p in extras:
        groups=OrderedDict()
        for r in rows(p):
            if r.get('item') and r.get('name') and r.get('url'):
                groups.setdefault(r['item'],[]).append((r['name'],r['url']))
        body=f'<h1>{escape(n)}</h1>'
        for g,links in groups.items():
            body+=f'<h2 class="shortcut-group">{escape(g)}</h2><ul class="shortcut-list">'
            for label,url in links:
                body+=f'<li><a href="{escape(url,quote=True)}" target="_blank" rel="noopener noreferrer">{escape(label)}</a></li>'
            body+='</ul>'
        (SITE/f).write_text(page(n,menu(f),body),encoding='utf-8')
    (SITE/'index.html').write_text(page('LSP Testers Menu',menu(),'<h1>LSP Testers Menu</h1><p>Kies een pagina in het menu.</p>'),encoding='utf-8')
    print(f'{len(envs)} omgevingen, {len(extras)} overige pagina(s)')
if __name__=='__main__':main()
