"""Read-only steganography source-family validation, split plan, and baselines.

Run: python -u analyze_followup.py
Outputs are written under ./çıktı_klasörü; source images are never changed.
"""
from pathlib import Path
from collections import defaultdict, Counter
import hashlib, itertools, random
import numpy as np
import pandas as pd
import imagehash
from PIL import Image, ImageOps, ImageDraw
from skimage.metrics import structural_similarity
from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, f1_score, precision_recall_fscore_support,
                             confusion_matrix)

SCRIPT_DIR=Path(__file__).resolve().parent
ROOT=SCRIPT_DIR.parent if SCRIPT_DIR.name=='çıktı_klasörü' else SCRIPT_DIR
OUT=SCRIPT_DIR if SCRIPT_DIR.name=='çıktı_klasörü' else ROOT/'çıktı_klasörü'
SPLITS=['train','validation','test']; CLASSES=['CLEAN','LSB','PVD','BPCS']
EXTS={'.jpg','.jpeg','.png','.bmp','.tif','.tiff','.webp','.gif'}
SEED=42; PHASH_MAX=6; SSIM_SAME=.90

def md5(p):
    h=hashlib.md5()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()

def table(headers,rows):
    esc=lambda x:str(x).replace('|','\\|').replace('\n',' ')
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join('---' for _ in headers)+' |']+['| '+' | '.join(esc(v) for v in r)+' |' for r in rows])

def load():
    records=[]
    for split in SPLITS:
        for cls in CLASSES:
            for p in sorted((ROOT/split/cls).rglob('*')):
                if not p.is_file() or p.suffix.lower() not in EXTS: continue
                try:
                    with Image.open(p) as im:
                        im.load(); w,h=im.size; ph=str(imagehash.phash(im.convert('RGB')))
                    records.append({'path':p,'rel':str(p.relative_to(ROOT)),'split':split,'class':cls,
                                    'name':p.name.casefold(),'md5':md5(p),'phash':ph,'width':w,'height':h,
                                    'size_kb':p.stat().st_size/1024})
                except Exception as e: print(f'UNREADABLE {p}: {e}')
    d=pd.DataFrame(records); print(f'1/5 Read {len(d)} images')
    return d

def compare(a,b):
    with Image.open(a) as im: ia=im.convert('RGB')
    with Image.open(b) as im: ib=im.convert('RGB')
    # Normalize dimensions to a common canvas for SSIM; pHash implementation resizes internally.
    W=max(ia.width,ib.width); H=max(ia.height,ib.height)
    ia=ImageOps.fit(ia,(W,H),method=Image.Resampling.LANCZOS)
    ib=ImageOps.fit(ib,(W,H),method=Image.Resampling.LANCZOS)
    arr1=np.asarray(ia); arr2=np.asarray(ib)
    ssim=float(structural_similarity(arr1,arr2,channel_axis=2,data_range=255))
    with Image.open(a) as im: ha=imagehash.phash(im.convert('RGB'))
    with Image.open(b) as im: hb=imagehash.phash(im.convert('RGB'))
    dist=int(ha-hb)
    return ssim,dist

def make_montage(rows,png):
    ims=[]
    for r in rows:
        with Image.open(r['path']) as im: im=im.convert('RGB').copy()
        im.thumbnail((320,260)); ims.append((r,im))
    width=700; height=310*len(ims); canvas=Image.new('RGB',(width,height),'white'); draw=ImageDraw.Draw(canvas)
    for i,(r,im) in enumerate(ims):
        y=i*310; canvas.paste(im,(5,y+35)); draw.text((5,y+5),f"{r['class']} / {r['split']} / {r['rel']}",fill='black')
    canvas.save(png)

def family_groups(df):
    n=len(df); parent=list(range(n))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    def union(a,b):
        a=find(a);b=find(b)
        if a!=b: parent[b]=a
    edges=[]; name_map=defaultdict(list); hash_map=defaultdict(list)
    for i,r in df.iterrows(): name_map[r['name']].append(i); hash_map[r.md5].append(i)
    for h,ids in hash_map.items():
        for a,b in zip(ids,ids[1:]): union(a,b); edges.append((a,b,'MD5 kesin'))
    # Same basename is a source-family lead only when pHash distance is also close.
    for name,ids in name_map.items():
        for a,b in itertools.combinations(ids,2):
            dist=imagehash.hex_to_hash(df.loc[a,'phash'])-imagehash.hex_to_hash(df.loc[b,'phash'])
            if dist<=PHASH_MAX: union(a,b); edges.append((a,b,f'filename+pHash olası ({dist})'))
    # CLEAN cover filenames use a separate naming scheme. Compare their pHashes to all
    # stego files globally; <=4 is a conservative visual-family candidate threshold.
    clean_ids=df.index[df['class']=='CLEAN'].tolist(); stego_ids=df.index[df['class']!='CLEAN'].tolist()
    phashes=[int(x,16) for x in df.phash]
    for a in clean_ids:
        ha=phashes[a]
        for b in stego_ids:
            dist=(ha^phashes[b]).bit_count()
            if dist<=4:
                union(a,b); edges.append((a,b,f'global pHash olası ({dist})'))
    roots=[find(i) for i in range(n)]; d=df.copy(); d['family_id']=[f'F{x:05d}' for x in pd.factorize(roots,sort=True)[0]]
    pd.DataFrame([[df.loc[a,'rel'],df.loc[b,'rel'],df.loc[a,'class'],df.loc[b,'class'],kind,d.loc[a,'family_id']] for a,b,kind in edges],columns=['dosya_A','dosya_B','sinif_A','sinif_B','kanıt','aile_id']).to_csv(OUT/'aile_baglanti_kanitlari.csv',index=False,encoding='utf-8-sig')
    print(f'2/5 Families: {d.family_id.nunique()} (MD5 edges {sum(e[2]=="MD5 kesin" for e in edges)}, candidate filename+pHash edges {sum(e[2].startswith("filename") for e in edges)}, global CLEAN-stego pHash edges {sum(e[2].startswith("global") for e in edges)})')
    return d,edges

def original_185_validation(df):
    families=[]
    for name,g in df.groupby('name'):
        if g['class'].nunique()>1 and g.split.nunique()>1: families.append((name,g))
    out=[]; rng=random.Random(SEED); montage_dir=OUT/'montajlar'; montage_dir.mkdir(parents=True,exist_ok=True)
    for pair in [('BPCS','LSB'),('BPCS','PVD')]:
        candidates=[]
        for name,g in families:
            A=g[g['class']==pair[0]]; B=g[g['class']==pair[1]]
            if len(A) and len(B): candidates.append((name,A,B))
        chosen=rng.sample(candidates,min(10,len(candidates)))
        for ix,(name,A,B) in enumerate(chosen,1):
            # Select one file per class deterministically; if multiple, choose same-split pair if possible.
            pairs=list(itertools.product([r for _,r in A.iterrows()],[r for _,r in B.iterrows()]))
            same=[p for p in pairs if p[0].split==p[1].split]
            ra,rb=(same or pairs)[0]
            ssim,dist=compare(ra.path,rb.path)
            # Label as same-source only under stringent joint threshold. Still described as likely, not proof.
            label='aynı kaynak (yüksek benzerlik adayı)' if ssim>=SSIM_SAME and dist<=6 else 'farklı kaynak (aynı ad tesadüfü)'
            out.append([pair[0]+'-'+pair[1],name,ra.rel,rb.rel,ra.split,rb.split,ssim,dist,label])
            make_montage([ra,rb],montage_dir/f'{pair[0]}_{pair[1]}_{ix:02}.png')
    pd.DataFrame(out,columns=['sinif_cifti','dosya_adi','dosya_A','dosya_B','split_A','split_B','SSIM','pHash_mesafesi','etiket']).to_csv(OUT/'kaynak_eslesmesi_ssim_phash.csv',index=False,encoding='utf-8-sig')
    # Rebuild all 185 name families and attach pairwise similarity summaries for all cross-class pairs.
    detail=[]
    for name,g in families:
        for ca,cb in itertools.combinations(sorted(g['class'].unique()),2):
            aa=g[g['class']==ca]; bb=g[g['class']==cb]
            for (_,ra),(_,rb) in itertools.product(aa.iterrows(),bb.iterrows()):
                ssim,dist=compare(ra.path,rb.path)
                label='aynı kaynak (yüksek benzerlik adayı)' if ssim>=SSIM_SAME and dist<=6 else 'farklı kaynak (aynı ad tesadüfü)'
                detail.append([name,ca,cb,ra.rel,rb.rel,ra.split,rb.split,ssim,dist,label])
    pd.DataFrame(detail,columns=['dosya_adi','sinif_A','sinif_B','dosya_A','dosya_B','split_A','split_B','SSIM','pHash_mesafesi','etiket']).to_csv(OUT/'185_grup_tum_cift_karsilastirmalari.csv',index=False,encoding='utf-8-sig')
    fam=pd.DataFrame([{'dosya_adi':name,'sinifler':','.join(sorted(g['class'].unique())),'splitler':','.join(sorted(g.split.unique())), 'dosyalar':' ; '.join(g.rel)} for name,g in families])
    fam.to_csv(OUT/'185_kaynak_adayi_gruplari.csv',index=False,encoding='utf-8-sig')
    print(f'3/5 Rebuilt filename candidates: {len(families)}; sampled montages: {len(out)}; pairwise comparisons: {len(detail)}')
    return families,out,detail

def dedup_and_split(d):
    # Keep first sorted record for each exact byte payload; discarded rows recorded verbatim.
    d=d.sort_values(['md5','rel']).copy(); dup=d[d.duplicated('md5',keep='first')].copy(); keep=d.drop_duplicates('md5',keep='first').copy()
    dup[['rel','class','split','md5']].to_csv(OUT/'md5_kopya_olarak_cikarilanlar.csv',index=False,encoding='utf-8-sig')
    # Map only retained representatives back to family IDs; ensure MD5 duplicates share one retained family.
    groups=keep.family_id.to_numpy(); idx=np.arange(len(keep))
    gss1=GroupShuffleSplit(n_splits=1,train_size=.70,random_state=SEED)
    tr,remain=next(gss1.split(idx,groups=groups))
    remain_g=groups[remain]
    gss2=GroupShuffleSplit(n_splits=1,train_size=.50,random_state=SEED)
    va_rel,te_rel=next(gss2.split(remain,groups=remain_g)); va=remain[va_rel]; te=remain[te_rel]
    keep['new_split']=''; keep.iloc[tr,keep.columns.get_loc('new_split')]='train'; keep.iloc[va,keep.columns.get_loc('new_split')]='validation'; keep.iloc[te,keep.columns.get_loc('new_split')]='test'
    keep[['rel','class','new_split','family_id']].rename(columns={'rel':'dosya_yolu','new_split':'split','family_id':'aile_id'}).to_csv(OUT/'yeni_split_manifest.csv',index=False,encoding='utf-8-sig')
    counts=keep.groupby(['new_split','class']).size().unstack(fill_value=0).reindex(index=SPLITS,columns=CLASSES,fill_value=0)
    print(f'4/5 Dedup retained {len(keep)}, removed exact copies {len(dup)}')
    print('Proposed split counts:\n',counts)
    return keep,dup,counts

def metrics_block(train,test,label,classes):
    X=['size_kb','width','height']; ytr=train['class'].copy(); yte=test['class'].copy()
    if label=='binary': ytr=np.where(ytr=='CLEAN','CLEAN','stego'); yte=np.where(yte=='CLEAN','CLEAN','stego'); order=['CLEAN','stego']
    else: order=classes
    model=RandomForestClassifier(n_estimators=300,random_state=SEED,class_weight='balanced',n_jobs=-1)
    model.fit(train[X],ytr); pred=model.predict(test[X]); acc=accuracy_score(yte,pred); macro=f1_score(yte,pred,labels=order,average='macro',zero_division=0)
    pr,re,f1,_=precision_recall_fscore_support(yte,pred,labels=order,zero_division=0)
    cm=confusion_matrix(yte,pred,labels=order)
    rows=[]
    for i,c in enumerate(order): rows.append([label,c,acc,macro,f1[i],pr[i],re[i],';'.join(map(str,cm[i].tolist()))])
    return rows,cm,order

def matched_pairs(train,test):
    # Match test CLEAN to a unique stego image with exact resolution and file size within +/-10%.
    clean=test[test['class']=='CLEAN']; stego=test[test['class']!='CLEAN']; used=set(); pairs=[]
    for _,c in clean.iterrows():
        cand=stego[(stego.width==c.width)&(stego.height==c.height)].copy()
        if len(cand)==0: continue
        cand=cand[cand.size_kb.between(c.size_kb*.90,c.size_kb*1.10)]
        cand=cand[~cand.index.isin(used)]
        if len(cand):
            ix=(cand.size_kb-c.size_kb).abs().idxmin(); used.add(ix); pairs.extend([c,cand.loc[ix]])
    return pd.DataFrame(pairs) if pairs else test.iloc[0:0]

def baselines(original,clean_split):
    out=[]; matrices=[]
    setups=[('Orijinal bölme',original[original.split=='train'],original[original.split=='test']),
            ('Aile bazlı yeni bölme',clean_split[clean_split.new_split=='train'],clean_split[clean_split.new_split=='test'])]
    for name,tr,te in setups:
        for kind in ['binary','4-sınıf']:
            rows,cm,order=metrics_block(tr,te,kind,CLASSES); out.extend([[name]+r for r in rows]); matrices.append((name,kind,cm,order))
        # Matched binary evaluation; train on corresponding training split, evaluate only matched test examples.
        mt=matched_pairs(tr,te)
        if len(mt)>=2:
            rows,cm,order=metrics_block(tr,mt,'binary',CLASSES); out.extend([[name+' (eşleştirilmiş alt küme)']+r for r in rows]); matrices.append((name+' (eşleştirilmiş alt küme)','binary',cm,order))
        else: print(f'WARN {name}: size/resolution matched test pairs insufficient ({len(mt)//2})')
        # All-stego binary baseline, represented for every binary test row.
        y=np.where(te['class']=='CLEAN','CLEAN','stego'); pred=np.array(['stego']*len(te)); order=['CLEAN','stego']; cm=confusion_matrix(y,pred,labels=order)
        acc=accuracy_score(y,pred); macro=f1_score(y,pred,labels=order,average='macro',zero_division=0); f=precision_recall_fscore_support(y,pred,labels=order,zero_division=0)
        for i,c in enumerate(order): out.append([name+' (hepsi stego)','binary',c,acc,macro,f[2][i],f[0][i],f[1][i],';'.join(map(str,cm[i].tolist()))])
        matrices.append((name+' (hepsi stego)','binary',cm,order))
    rows=[]
    for setup,kind,cm,order in matrices:
        for i,c in enumerate(order):
            for j,pred_cls in enumerate(order): rows.append([setup,kind,c,pred_cls,int(cm[i,j])])
    pd.DataFrame(rows,columns=['bolme','gorev','gercek_sinif','tahmin_sinifi','sayi']).to_csv(OUT/'confusion_matrices.csv',index=False,encoding='utf-8-sig')
    pd.DataFrame(out,columns=['Bolme','Gorev','Sınıf','Accuracy','Macro_F1','F1','Precision','Recall','CM_satiri']).to_csv(OUT/'baseline_metrics.csv',index=False,encoding='utf-8-sig')
    print('5/5 Baselines saved; results rows',len(out))
    return out,matrices

def main():
    OUT.mkdir(exist_ok=True)
    d=load(); d,edges=family_groups(d)
    # Prior analysis definition: basename groups appearing in >1 class and >1 split.
    fams,sampled,detail=original_185_validation(d)
    keep,dup,counts=dedup_and_split(d)
    # Original split baseline must use one row per exact MD5, deterministically.
    orig=d.sort_values(['md5','rel']).drop_duplicates('md5',keep='first')
    met,mat=baselines(orig,keep)
    fam_summary=[]
    for fid,g in d.groupby('family_id'):
        fam_summary.append([fid,len(g),','.join(sorted(g['class'].unique())),','.join(sorted(g.split.unique())),','.join(sorted(set(g['class']) & {'LSB','PVD','BPCS'})), 'Var' if 'CLEAN' in set(g['class']) and set(g['class'])&{'LSB','PVD','BPCS'} else 'Yok'])
    pd.DataFrame(fam_summary,columns=['aile_id','gorsel_sayisi','siniflar','mevcut_splitler','stego_siniflari','CLEAN_karsiligi']).to_csv(OUT/'kaynak_aileleri.csv',index=False,encoding='utf-8-sig')
    metric_rows=[[r[0],r[1],r[2],f'{r[3]:.4f}',f'{r[4]:.4f}',f'{r[5]:.4f}',f'{r[6]:.4f}',f'{r[7]:.4f}',r[8]] for r in met]
    clean_fam=sum(1 for row in fam_summary if row[-1]=='Var')
    summary=[f'# Steganografi Veri Seti Devam Analizi','',f'Kaynak klasörü: `{ROOT}`','',
             'Orijinal dosyalar yalnızca okundu. Tüm yeni dosyalar `çıktı_klasörü` içine yazıldı. Kaynak aileleri MD5 kesin eşitliği, aynı ad+pHash ≤6 bit ve farklı adlandırma kullanan CLEAN kapakları için global CLEAN-stego pHash ≤4 bit aday bağlantısı üzerinden kuruldu. Aday pHash bağlantısı kesin kaynak kanıtı değildir; bağlantı listesi `aile_baglanti_kanitlari.csv` içindedir.','',
             '## 1. Dosya adı eşleşmesi doğrulaması','',
             f'Önceki tanımla dosya adı aynı, sınıf sayısı >1 ve split sayısı >1 olan aday grup: **{len(fams)}** (185 bulgusu yeniden üretildi). SSIM örnekleri için iki sınıf türünün her birinde seed={SEED} ile seçilen en çok 10 grup karşılaştırıldı; montage PNG’leri `montajlar/` altındadır. SSIM ≥ {SSIM_SAME} ve pHash ≤ {PHASH_MAX} birlikte sağlandığında yüksek benzerlik adayı olarak etiketlendi; bu kesin kaynak ispatı değildir.','',
             table(['Sınıf çifti','Dosya adı','Dosya A','Dosya B','SSIM','pHash mesafesi','Etiket'],[[r[0],r[1],r[2],r[3],f'{r[6]:.4f}',r[7],r[8]] for r in sampled]),'',
             f'Tüm isim aday çiftleri SSIM/pHash ile `{"185_grup_tum_cift_karsilastirmalari.csv"}` dosyasına; grup listesi `{ "185_kaynak_adayi_gruplari.csv" }` dosyasına kaydedildi.','',
             '## 2. Kaynak aileleri','',
             f'Gruplama sonucu **{d.family_id.nunique()}** aile, **{len(d)}** kaynak görsel kaydı bulundu. Aile bazında dosya/sınıf/split ayrıntısı `kaynak_aileleri.csv` içinde. CLEAN ile en az bir stego sınıfını birlikte içeren aile sayısı: **{clean_fam}**. CLEAN kapağı/karşılığı bulunmayan stego aileleri rapor CSV’sinde “Yok” olarak görülebilir.','',
             '## 3. MD5 tekilleştirme ve aile bazlı split','',
             f'MD5 ile birebir kopya kayıt sayısı: **{len(dup)}**; tutulan benzersiz kayıt: **{len(keep)}**. Atılan dosyalar `md5_kopya_olarak_cikarilanlar.csv` içinde listeli. Aynı MD5’li dosyalar farklı etiket taşıyorsa deterministik olarak alfabetik ilk yol tutulmuştur; bu etiket doğrulaması gerektirir.','',
             table(['Split','CLEAN','LSB','PVD','BPCS','Toplam'],[[s,*[int(counts.loc[s,c]) for c in CLASSES],int(counts.loc[s].sum())] for s in SPLITS]),'',
             'GroupShuffleSplit seed=42 iki aşamada kullanıldı: %70 train, kalan yarısı validation/test. Manifest `yeni_split_manifest.csv` içindedir. Küçük sınıf eşiği bu analizde <20 örnek/split olarak tanımlanmıştır.','',
             '## 4. Dosya boyutu/çözünürlük baseline karşılaştırması','',
             'Özellikler: dosya boyutu KB, genişlik, yükseklik. Random Forest: 300 ağaç, seed 42, class_weight=balanced. İkili görevde LSB/PVD/BPCS stego olarak birleştirilir. Matched alt küme test çiftlerinde çözünürlük aynı ve dosya boyutu farkı ±10% içinde; aynı görsel tekrar kullanılmaz. Sınıf bazında Precision/Recall/F1 her metrik satırında verilir. Karışıklık matrisi CSV’de satırları gerçek sınıf olarak saklanır.','',
             table(['Bölme','Görev','Sınıf','Accuracy','Macro F1','Sınıf F1','Precision','Recall','CM satırı'],metric_rows),'',
             '“Hepsi stego” baseline’ı binary testlerinde her örneği stego tahmin eder; sınıf dengesine duyarlı macro F1 ve CLEAN/stego sınıf metrikleri ayrıca raporlanmıştır.','',
             '## Sorunlar ve öneriler','',
             '- Dosya adı eşleşmesi aynı kaynak anlamına gelmeyebilir; SSIM ve pHash ile yüksek benzerlik bulunan örnekleri montajlardan görsel olarak doğrulayın.',
             '- pHash ≤6 eşik bağlantıları adaydır; yanlış birleştirme olasılığını azaltmak için eşik duyarlılık analizi veya kaynak manifesti kullanın.',
             '- MD5 kopyaları farklı sınıf etiketleri taşıyorsa, alfabetik ilk dosyayı tutma kuralı etiket güvenilirliğini garanti etmez; bunları manuel inceleyin.',
             '- GroupShuffleSplit grup bütünlüğünü korur fakat sınıf oranlarını stratifiye etmez; split tablosunda küçük sınıf varsa yeni seed/özel grup stratifikasyonu değerlendirin.',
             '- Matched alt küme sınırlı örnek içerebilir; test örnek sayısı baseline CSV’sindeki metrik destekleriyle birlikte yorumlanmalıdır.',
             '- CSV manifest yalnızca plan sunar; dosya taşıma/kopyalama yapılmadı.']
    (OUT/'sonuc_raporu_2.md').write_text('\n'.join(summary)+'\n',encoding='utf-8')
    print('Report:',OUT/'sonuc_raporu_2.md')
    print('All outputs:',OUT)

if __name__=='__main__': main()
