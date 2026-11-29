from pathlib import Path
import json, re, subprocess
from datetime import datetime
root=Path(__file__).resolve().parents[1]
folder=root/'certificates'
folder.mkdir(exist_ok=True)
items=[]
for pdf in sorted(folder.glob('*.pdf')):
    raw=subprocess.check_output(['pdftotext','-layout',str(pdf),'-'],text=True)
    lines=[s.strip() for s in raw.splitlines() if s.strip()]
    title=next((lines[i+1] for i,s in enumerate(lines[:-1]) if re.search(r'for successfully completing|pour avoir réussi le',s,re.I)),pdf.stem.replace('_',' '))
    date=re.search(r'\b(\d{1,2})\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+(\d{4})\b',raw,re.I)
    iso=datetime.strptime(date.group(0),'%d %b %Y').date().isoformat() if date else ''
    issuer=next((s for s in lines if re.match(r'offered by|proposé par',s,re.I)),'')
    issuer=re.sub(r'^(offered by|proposé par)\s+','',issuer,flags=re.I)
    ident=re.search(r'Cert ID:\s*([\w-]+)',raw)
    key=ident.group(1) if ident else pdf.stem
    if any(x['id']==key for x in items): continue
    preview=pdf.with_suffix('.png')
    subprocess.run(['pdftoppm','-f','1','-l','1','-scale-to','1000','-png','-singlefile',str(pdf),str(preview.with_suffix(''))],check=True)
    items.append(dict(id=key,title=title,issuer=issuer,date=iso,pdf=pdf.name,preview=preview.name))
items.sort(key=lambda x:(x['date'],x['title']),reverse=True)
(folder/'index.json').write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
