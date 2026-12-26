"""Çevrimdışı R matrisi okuyucusu. Ağ veya yerel dosya erişimi gerektirmez."""
import json,csv,argparse
from pathlib import Path
from collections import defaultdict
from rapor import SCEN,NAMES
def build(src,dest):
    data={}
    files=list((src/'R').glob('*/*.csv'))
    for path in sorted(files):
        a,b,m,k=path.stem.split('_')
        sc=path.parent.name
        label=NAMES[a]+('' if b=='-' else ' · '+('Örnek' if b=='ornek' else 'K-ortalama')+' × '+m)
        with path.open(encoding='utf-8-sig') as f:
            it=csv.reader(f);next(it)
            mat=[[round(float(v),6) for v in row[1:] if v] for row in it]
        data.setdefault(sc,{}).setdefault(label,{})[k]=mat
    s=Path('gezgin_sablon.html').read_text()
    d={s:data[s] for s in SCEN if s in data}
    dest.write_text(s.replace('MATRIS_VERILERI',json.dumps(d,ensure_ascii=False,separators=(',',':'))).replace('KOSUL_LISTESI',json.dumps(SCEN,ensure_ascii=False)),encoding='utf-8')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--inpath',type=Path,default=Path('sonuc'));p.add_argument('--html',type=Path,default=Path('Gorev_Matrisleri.html'))
    a=p.parse_args();build(a.inpath,a.html)
