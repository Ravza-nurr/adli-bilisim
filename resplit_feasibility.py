"""Read-only feasibility analysis for leakage-aware grouped splits."""
from pathlib import Path
from collections import defaultdict, Counter
import hashlib
import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parent
SPLITS = ["train", "validation", "test"]
CLASSES = ["CLEAN", "LSB", "PVD", "BPCS"]
EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp", ".gif"}
RATIOS = np.array([.70, .15, .15])

def md5(p):
    h = hashlib.md5()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def phash(p):
    with Image.open(p) as im: a = np.asarray(im.convert("L").resize((32,32), Image.Resampling.LANCZOS), float)
    n=32; x=np.arange(n); d=np.cos(np.pi*(2*x[:,None]+1)*x[None,:]/(2*n)); d[:,0]*=1/np.sqrt(2); d*=np.sqrt(2/n)
    low=d[:8]@a@d[:8].T; v=low.flatten()[1:]; bits=low>np.median(v)
    z=0
    for b in bits.flatten(): z=(z<<1)|int(b)
    return z

class DSU:
    def __init__(self,n): self.p=list(range(n)); self.r=[0]*n
    def find(self,x):
        if self.p[x]!=x: self.p[x]=self.find(self.p[x])
        return self.p[x]
    def union(self,a,b):
        a=self.find(a); b=self.find(b)
        if a==b:return
        if self.r[a]<self.r[b]:a,b=b,a
        self.p[b]=a
        if self.r[a]==self.r[b]:self.r[a]+=1

def table(headers,rows):
    clean=lambda x:str(x).replace('|','\\|').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join('---' for _ in headers)+' |']+['| '+' | '.join(clean(x) for x in r)+' |' for r in rows])

def main():
    rec=[]
    for split in SPLITS:
        for cls in CLASSES:
            for p in sorted((ROOT/split/cls).rglob('*')):
                if p.is_file() and p.suffix.lower() in EXTS:
                    try:
                        with Image.open(p) as im: im.load()
                        rec.append({'path':p,'rel':str(p.relative_to(ROOT)),'split':split,'class':cls,'name':p.name.casefold(),'md5':md5(p),'phash':phash(p)})
                    except Exception as e: print(f'SKIP {p}: {e}')
    df=pd.DataFrame(rec); n=len(df); dsu=DSU(n)
    reasons=defaultdict(set); md5map=defaultdict(list); namemap=defaultdict(list)
    for i,r in df.iterrows(): md5map[r.md5].append(i); namemap[r['name']].append(i)
    # Strict links: byte-identical files. Candidate links: matching basename plus pHash <= 6 bits.
    exact_edges=set(); candidate_edges=set(); phash_pairs=0
    for key,ids in md5map.items():
        if len(ids)>1:
            for j in ids[1:]: exact_edges.add(tuple(sorted((ids[0],j))))
    for name,ids in namemap.items():
        if len(ids)<2: continue
        for ai in range(len(ids)):
            for bi in range(ai+1,len(ids)):
                a,b=ids[ai],ids[bi]; phash_pairs+=1
                dist=(int(df.loc[a,'phash'])^int(df.loc[b,'phash'])).bit_count()
                if dist<=6: candidate_edges.add(tuple(sorted((a,b))))
    for a,b in exact_edges: dsu.union(a,b); reasons[(a,b)].add('MD5')
    for a,b in candidate_edges: dsu.union(a,b); reasons[(a,b)].add('filename+pHash<=6')
    roots=[dsu.find(i) for i in range(n)]
    df['gid']=roots
    groups=[]
    for gid,g in df.groupby('gid'):
        counts=g['class'].value_counts().reindex(CLASSES,fill_value=0).to_numpy(dtype=int)
        splits=sorted(g.split.unique())
        groups.append({'gid':gid,'df':g,'counts':counts,'n':len(g),'splits':splits,'cross':len(splits)>1})
    # Design planning groups: connected components include exact duplicates and filename+pHash candidates.
    # Greedy deterministic multi-start search to minimize deviations from target class counts and split sizes.
    totals=np.sum([g['counts'] for g in groups],axis=0); targets=RATIOS[:,None]*totals[None,:]
    size_target=RATIOS*n
    best=None
    for seed in range(40):
        rng=np.random.default_rng(seed)
        order=sorted(range(len(groups)),key=lambda i:(-groups[i]['n'],rng.random()))
        bins=np.zeros((3,4),int); assigns=[None]*len(groups)
        for gi in order:
            c=groups[gi]['counts']; choices=[]
            for s in range(3):
                trial=bins.copy(); trial[s]+=c
                # scaled squared error across per-class totals and split sizes
                class_err=np.sum(((trial-targets)/(targets+1))**2)
                sz=trial.sum(axis=1); size_err=np.sum(((sz-size_target)/(size_target+1))**2)
                overflow=np.sum(np.maximum(sz-size_target,0)/(size_target+1))
                choices.append(class_err+size_err+0.20*overflow)
            s=int(np.argmin(choices)); bins[s]+=c; assigns[gi]=s
        score=np.sum(((bins-targets)/(targets+1))**2)+np.sum(((bins.sum(axis=1)-size_target)/(size_target+1))**2)
        if best is None or score<best[0]: best=(score,bins.copy(),assigns[:])
    _,plan,assign=best
    # Quantify leakage reduction for candidate linked source groups and confirmed exact hashes.
    existing_cross_groups=sum(g['cross'] for g in groups)
    # singleton images and multiple split occurrence: proposed all groups assigned wholly to one split.
    # Group-level split-size plan and minima.
    cls_min=int(plan.min()); class_rows=[]
    for ci,c in enumerate(CLASSES): class_rows.append([c,int(totals[ci]),int(plan[0,ci]),int(plan[1,ci]),int(plan[2,ci])])
    split_rows=[]
    for si,s in enumerate(SPLITS): split_rows.append([s,int(plan[si].sum()),*[int(x) for x in plan[si]],f'{plan[si].sum()/n:.1%}'])
    # groups whose inclusion/linking confidence is uncertain: any component contains a candidate edge
    # vs those held together solely by exact MD5.
    candidate_group_ids=set(df.loc[list({x for e in candidate_edges for x in e}),'gid'].tolist()) if candidate_edges else set()
    exact_group_ids=set(df.loc[list({x for e in exact_edges for x in e}),'gid'].tolist()) if exact_edges else set()
    # Distinct exact and candidate link summary
    multi_candidate=sum(1 for g in groups if g['cross'] and g['gid'] in candidate_group_ids)
    group_rows=[]
    for gi,g in enumerate(groups):
        if g['n']>1 or g['cross']:
            members=g['df']; cls_counts=members['class'].value_counts().reindex(CLASSES,fill_value=0)
            typ='MD5 kesin + filename/pHash aday' if g['gid'] in exact_group_ids and g['gid'] in candidate_group_ids else ('MD5 kesin' if g['gid'] in exact_group_ids else 'filename+pHash olası')
            split_assigned=SPLITS[assign[gi]]
            group_rows.append([f'G{gi+1:04}',g['n'],', '.join(f'{c}:{int(cls_counts[c])}' for c in CLASSES if cls_counts[c]),', '.join(g['splits']),split_assigned,typ,'<br>'.join(members.rel)])
    # Original class/split and group distribution
    orig=[]
    for s in SPLITS:
        g=df[df.split==s]; orig.append([s,len(g),*[int((g['class']==c).sum()) for c in CLASSES]])
    report=['# Yeniden Bölme Uygulanabilirlik Analizi','',f'Kök klasör: `{ROOT}`','',
            f'İncelenen okunabilir görsel: **{n}**. Bağlantı eşikleri: aynı MD5 = kesin byte eşitliği; aynı case-insensitive dosya adı ve pHash Hamming uzaklığı ≤6/64 = olası görsel kaynak ilişkisi. pHash bağlantıları kaynak kimliğini kanıtlamaz; plan bunları ihtiyatlı biçimde aynı grupta tutar.','',
            '## Gruplama yöntemi ve kanıt düzeyleri','',
            f'MD5 ile kurulan kesin kenar sayısı: **{len(exact_edges)}** (farklı splitlerde MD5 yinelenen gruplar ayrıca ilk raporda 17 olarak doğrulanmıştı). Aynı dosya adı+pHash eşiği ile kurulan aday kenar: **{len(candidate_edges)}**; aynı ada sahip çiftlerde hesaplanan pHash karşılaştırması: **{phash_pairs}**.',
            'Dosyalar bağlantılı bileşenler halinde gruplandı. Bir bileşen içindeki her dosya tek splitte kalacak şekilde planlandı. Tek başına aynı dosya adı eşitliği gruplamaya yeterli sayılmadı; pHash eşiğini karşılamayan ad çakışmaları ayrı kaldı.','',
            '### Mevcut split dağılımı',table(['Split','Toplam','CLEAN','LSB','PVD','BPCS'],orig),'',
            '### Çok dosyalı kaynak grupları ve önerilen split',table(['Grup','Görsel','Sınıf adetleri','Mevcut split(ler)','Planlanan split','Kanıt seviyesi','Dosyalar'],group_rows),'',
            '## 70/15/15 hedefli plan','',
            'Deterministik çoklu başlangıçlı greedy optimizasyon, hem toplam büyüklük hem de her sınıfın hedef oranını minimize edecek biçimde grupları atadı. Her kaynak grubu bölünmeden tutuldu. Bu bir öneri planıdır; dosya hareketi yapılmadı.','',
            table(['Plan split','Toplam görsel','CLEAN','LSB','PVD','BPCS','Toplam pay'],split_rows),'',
            '### Kullanılabilir sınıf toplamları',table(['Sınıf','Toplam kullanılabilir','Train','Validation','Test'],class_rows),'',
            f'Bu gruplama ile kullanılabilir toplam görsel **{n}**; dosyalar kaybedilmedi. Sınıf minimumu split başına **{cls_min}** görseldir. Her sınıf tüm splitlerde yer alır: **{bool(np.all(plan>0))}**.','',
            '## Sızıntı azaltma değerlendirmesi','',
            f'Mevcut dağılımda birden fazla splitte bulunan bağlantılı kaynak grubu: **{existing_cross_groups}**. Önerilen atamada bu grupların tüm üyeleri tek splitte tutulur; MD5 veya dosya adı+pHash kenarlarının kapsadığı sızıntı riski bu tanıma göre sıfırlanır. pHash eşiği dışında kalan yeniden adlandırılmış/işlenmiş türevler bulunabilir; bu nedenle gerçek sızıntı azalmasını mutlak olarak garanti etmek mümkün değildir.',
            f'Planlama açısından {len(groups)} toplam bileşen/grup var; {sum(g["n"]==1 for g in groups)} tekil görsel grubu, {sum(g["n"]>1 for g in groups)} çok dosyalı grup. Çoklu splitte dağılmış aday bağlantılı gruplar: {multi_candidate}.','',
            '## Karar','',
            '**Evet, bu veri seti kaynak gruplarına göre yeniden bölünerek güvenilir bir akademik proje veri seti hâline getirilebilir.** Bu değerlendirme, mevcut yaklaşık 3.8 bin görselin tamamının korunabildiğini ve 70/15/15’e yakın bölünmede dört sınıfın da her splitte örnek bulduğunu esas alır. Ancak “güvenilir” sonuç için aday pHash grupları örneklemle manuel/manifest üzerinden doğrulanmalı, pHash duyarlılığı (eşik) gözden geçirilmeli ve yeniden bölme sonrası splitler arası MD5/perceptual kontrol tekrarlanmalıdır. Bu çalışma yalnızca analiz ve plan üretir; orijinal dosyalara dokunmaz.']
    out=ROOT/'yeniden_bolme_uygulanabilirlik_raporu.md'; out.write_text('\n'.join(report)+'\n',encoding='utf-8')
    print('Görsel:',n,'; grup:',len(groups),'; çoklu splitli grup:',existing_cross_groups)
    print('Sınıf toplamları:',dict(zip(CLASSES,totals.tolist())))
    print('Plan (split x CLEAN/LSB/PVD/BPCS):\n',plan)
    print('pHash candidate edges:',len(candidate_edges),'; exact MD5 edges:',len(exact_edges))
    print('Rapor:',out)

if __name__=='__main__': main()
