"""CSV tablolarından deney notunu oluşturur. Başlık ve yorumlar arşivlenen koşuya aittir."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import matplotlib.font_manager as fm
import pandas as pd
import numpy as np
import argparse
from rapor import key,NAMES,SCEN,compact
ap=argparse.ArgumentParser()
ap.add_argument('--inpath',type=Path,default=Path('sonuc'))
ap.add_argument('--pdf',type=Path,default=Path('Gorev_Yonlendirme_Raporu.pdf'))
ap.add_argument('--kismi',action='store_true')
args=ap.parse_args();base=args.inpath
for wt,file,weight in [('r','Inter_400Regular','normal'),('b','Inter_700Bold','bold')]:
    f=Path('/usr/share/fonts/truetype/artifacts/inter')/(file+'.ttf')
    if not f.exists():f=fm.findfont(fm.FontProperties(family='DejaVu Sans',weight=weight))
    pdfmetrics.registerFont(TTFont(wt,str(f)))
p=Canvas(str(args.pdf),pagesize=A4)
p.setTitle("Sıralı görev yönlendirme | Parametre izolasyonu")
p.setAuthor("Görev tanıma araştırması")
W,H=A4;L=34;R=W-L;A=R-L
ink='#132F47';gray='#445E72';bar='#065F5B';pale='#DFF4ED';light='#F1F5F8';line='#D7E1E7';white='#FFFFFF';rust='#963D1E'
def rect(x,y,w,h,c):
    p.setFillColor(HexColor(c));p.rect(x,H-y-h,w,h,fill=1,stroke=0)
def text(x,y,s,n=10,f='r',cl=ink,right=False,maxw=None):
    s=str(s)
    if maxw:
        n=min(n,n*maxw/max(.1,pdfmetrics.stringWidth(s,f,n)))
    w=pdfmetrics.stringWidth(s,f,n)
    if x+w*(not right)>R+1 or x-w*right<L-1 or y>827 or n<6.8:print('Sınır',round(n,2),s)
    p.setFont(f,n);p.setFillColor(HexColor(cl))
    (p.drawRightString if right else p.drawString)(x,H-y,s)
def para(y,s,n=10.2,l=14.5,x=L,w=A,cl=gray,limit=None):
    buf=''
    for a in s.split():
        if pdfmetrics.stringWidth((buf+' '+a).strip(),'r',n)>w:
            text(x,y,buf,n,'r',cl);buf=a;y+=l
        else:buf=(buf+' '+a).strip()
    text(x,y,buf,n,'r',cl)
    if limit and y>limit:print('Satır',y,limit,buf)
    return y
def start(n,part,title,sub):
    if n>1:p.showPage()
    rect(L,25,16,4,bar);text(L+24,31,'SÜREKLİ ÖĞRENME     /     '+part,8.1,'b',bar)
    text(R,31,'21 ARALIK 2026     •     DENEY RAPORU',8.1,'b',gray,True)
    text(L,69,title,22,'b',ink,maxw=A)
    para(92,sub,10.2,14,limit=120)
    rect(L,798,A,.7,line)
    text(L,817,'PARAMETRE İZOLASYONU     /     GÖREV TANIMA',8,'b',gray)
    text(R,817,f'{n:02d}    /    07',8,'b',bar,True)
def title(y,s):text(L,y,s,13.4,'b',maxw=A)
def box(y,h,heading,msg):
    rect(L,y,A,h,pale);rect(L,y,3,h,bar)
    text(L+13,y+19,heading,11.1,'b',bar,maxw=A-25)
    para(y+37,msg,9.6,13.5,L+13,A-25,ink,y+h-6)
def table(y,heads,data,width,height=22,font=9.1,focus=()):
    w=np.array(width)*A/sum(width)
    for j,record in enumerate([heads]+data):
        top=y+height*j
        hl=(j-1) in focus
        if j==0 or hl or j%2:rect(L,top,A,height,ink if j==0 else pale if hl else light)
        if j:rect(L,top+height-.5,A,.5,line)
        x=L
        for k,v in enumerate(record):
            text(x+6 if k==0 else x+w[k]-6,top+height*.65,v,font-.4 if j==0 else font,'b' if j==0 or hl else 'r',white if not j else ink,k!=0,w[k]-11)
            x+=w[k]
    return y+height*(1+len(data))
def fig(y,filename,height):
    p.drawImage(str(base/'grafikler'/filename),L,H-y-height,width=A,height=height,mask='auto',preserveAspectRatio=True,anchor='c')
def tr(v):return f'{v:.2f}'.replace('.',',')
def signed(v):return ('+' if v>0 else '−' if v<0 else '')+tr(abs(v))
def num(v):return f'{int(round(v)):,}'.replace(',','.')
s=pd.read_csv(base/'adim_ozet.csv')
data=s.set_index(['senaryo','yontem','temsil','M','t'])
def row(meth,m=8,kind='ornek',sc='ana',t=15):
    return data.loc[(sc,*key(meth,m,kind),t)]
def pm(r,col='A'):return compact(r[col+'_ort'],r[col+'_ss'])
methods=list(NAMES)[:6]
def group(m):
    records=[]
    for i in methods:
        r=row(i,m)
        records.append([NAMES[i],pm(r),pm(r,'F'),pm(r,'yeni'),num(r.toplam_ort),pm(r,'sure_sn')])
    return records
start(1,'ANA BULGU','Sınırlı bellekle doğru uzmanı seçmek','Üç kaynaktan 15 görev sırayla eklendi. Son aşamada 5.797 test görüntüsünü kaynak ve görev etiketini vermeden yönlendirdik. Her göreve eşit ağırlık verdik.')
box(124,83,'Sekiz örnekte operatör seçimi 3,93 puan kazandırdı.','Saklanan örnekler sabitken doğruluk %64,38’den %68,31’e çıktı. Aynı örnekleri tekrar kullanan MLP %55,91, otokodlayıcı kapısı %77,07 aldı. K-ortalama merkezleriyle aynı operatör seçimi, ham piksel yönteminin 0,99 puan gerisinde kaldı.')
hd=['Yöntem','Doğru %','Bozulma','Yeni %','Sayı adedi','CPU sn']
ww=[116,81,81,79,77,81]
title(236,'Ana tablo   /   Görev başına 8 rastgele örnek')
table(249,hd,group(8),ww,22,8.9,[1])
title(435,'Bellek artırıldığında   /   Görev başına 20 rastgele örnek')
table(448,hd,group(20),ww,22,8.9,[1])
para(622,'Değerler üç tohumun ortalaması ± örnek standart sapmasıdır. Bozulma, ilk 14 görevdeki en iyi oran ile son oran arasındaki ortalama puan farkıdır. Yeni sütunu 15. görevin doğruluğudur. İlk 15 aşamanın ortalaması ayrıca CSV tablolarındadır.',9.3,13.2,limit=664)
para(677,'Sayı adedi, parametreler ve tutulan verilerin toplamıdır. Seçilen en çok üç işlemin kimliği ayrıca kaydedilir. Toplu MLP için 7.695 parametreye saklanan 15.858 eğitim görüntüsünün 1.014.912 değeri eklendi. Otokodlayıcı ve iki belleksiz ağ satırı her iki tabloda aynı koşuyu gösterir.'.replace('iki belleksiz ağ','örnek bütçesinden bağımsız iki ağ'),9.3,13.2,limit=728)
para(745,'Süre, 15 aşamanın tüm güncelleme ve testlerinin toplam işlemci saniyesidir. İşlem seçimiyle kazanılan doğruluğun karşılığında daha fazla hesaplama yapıldı. Mutlak süreler bu ortama özgüdür.',9.3,13.2,limit=785)

start(2,'GÖREV AKIŞI','Görev sayısı arttığında ne değişti?','1–5 Optdigits, 6–10 MNIST ve 11–15 Fashion-MNIST. Her kaynağın sınıf kimlikleri 01, 23, 45, 67 ve 89 olarak çiftlendi. Her adımda o zamana kadar gelen bütün görevler sınandı.')
fig(118,'ana_ornek_8.png',284)
title(425,'Operatör seçimi eksi rakip   /   Aynı tohumdaki fark, yüzde puan')
dif=pd.read_csv(base/'eslesmis_fark.csv')
def diff(m,k,ref='arac_ornek',sc='ana',t=15):
    return dif[(dif.senaryo==sc)&(dif.M==m)&(dif.t==t)&(dif.sol==ref)&(dif.sag==k)].iloc[0]
rr=[]
for i in ['piksel','sirali','tekrar','kapi','toplu','arsiv']:
    z=diff(8,i+'_ornek' if i in ('piksel','tekrar','arsiv') else i)
    rr.append([NAMES[i]]+[signed(z['tohum_'+str(j)]) for j in [101,102,103]]+[signed(z.ortalama)+' ± '+tr(z.ss)])
table(439,['Rakip','101','102','103','Ortalama ± ss'],rr,[161,70,70,70,136],22,9.2,[0,2])
box(611,79,'Rastgele örnekler üzerindeki kazanç üç tohumda da pozitif.','Operatör seçimi aynı sekiz referansla piksele göre 2,95 ile 5,77 puan kazandırdı. Otokodlayıcının gerisinde kaldı. Tohum sayısı üç ve test kümesi ortak. Bu sayılar genellenebilir bir üstünlük kanıtı sunmuyor.')
para(715,'Sıralı MLP her aşamada tek bir yeni görev etiketini görüyor. Son adımda bir tohum 15. görevi, diğer iki tohum 14. görevi tamamen doğru yönlendirirken kalan görevlerde doğru sayısı sıfırdı. Bu yüzden makro doğruluk üçünde de %6,67, yeni görev oranı ise çok değişkendi.',9.8,14,limit=780)

start(3,'KONTROLLER','Merkez seçiminin etkisi daha büyük','K-ortalama bir öğrenme algoritması olduğu için ayrı bir kontrol olarak tutuldu. Katı öğrenmesiz koşul yalnızca saklanan gerçek örneklere dayanıyor. Her satırın referans bütçesi sabit.')
title(131,'15. adımdaki ortalama doğru yönlendirme (%)')
q=[]
for m in [8,20]:
    for kind in ['ornek','merkez']:
        a,b,c=[row(method,m,kind) for method in ('piksel','arac','arsiv')]
        q.append([('Örnek' if kind=='ornek' else 'K-ortalama')+f'  ·  {m}',pm(a),pm(b),signed(b.A_ort-a.A_ort),pm(c)])
table(144,['Temsil ve M','Piksel','Operatör','Katkı (puan)','Geçmişle seçim'],q,[116,102,102,90,115],24,9.4,[0,2])
para(285,'Geçmişle seçim kolu, tüm görülen görevlerin eğitim ve doğrulama verisine yeniden erişti. Bu ek kontrolün ölçek hesabı da eski kurala dayanıyor. Karşılaştırma, bilgi avantajını gösterir. Bu yöntemin her tohumda en iyi sonucu vermesi gerekmiyor.',9.4,13.5,limit=330)
title(354,'K-ortalama eksi rastgele örnek   /   Operatör seçimi, puan')
a=[]
for m in (8,20):
    q=diff(m,'arac_ornek','arac_merkez')
    a.append([f'M = {m}']+[signed(q['tohum_'+str(j)]) for j in [101,102,103]]+[signed(q.ortalama)+' ± '+tr(q.ss)])
table(367,['Bütçe','101','102','103','Ortalama ± ss'],a,[110,90,90,90,135],22)
box(450,78,'İki temsil arasındaki fark, belirlenen 2 puanlık eşiği aştı.','8 merkezde 14,11 puan, 20 merkezde 9,80 puan fark var. Merkezler sınıfların iç çeşitliliğini daha iyi özetliyor olabilir. Bu açıklamayı ayrıca sınamak gerekir. Kümelemeli sonuçları öğrenmesiz yöntem diye sunmuyoruz.')
title(554,'Hatanın kaynağı   /   M = 8, ortalama görüntü sayısı')
tab=[]
for i in methods:
    r=row(i)
    tab.append([NAMES[i],pm(r,'kaynak_hata'),pm(r,'gorev_hata'),pm(r,'mikro')])
table(567,['Yöntem','Kaynak yanlış','Kaynak doğru, görev yanlış','Mikro %'],tab,[135,115,160,105],21.5,9,[1])
para(740,'Kaynak, tahmin edilen uzmanın veri kümesinden çıkarıldı. Mikro oran her görüntüye eşit ağırlık verir. Operatör seçimi kaynak hatalarını azaltırken aynı kaynak içindeki yanlış kararlar ortalamada arttı.',9.5,13.5,limit=782)
if args.kismi:p.save();raise SystemExit

def comparisons(cases,head='Koşul',m=8):
    rs=[]
    for code,t,n in cases:
        rs.append([n]+[pm(row(i,m,'ornek',code,t)) for i in methods])
    return [head,'Piksel','Operatör','Sıralı MLP','MLP + örnek','Kapı','Toplu MLP'],rs
def comparebox(cases,y,head='Koşul',m=8):
    hh,rs=comparisons(cases,head,m)
    return table(y,hh,rs,[95,72,75,69,76,72,72],22,8.35)
def reps(cases,y):
    return table(y,['Koşul','8 örnek','8 merkez','20 örnek','20 merkez'],
        [[n]+[pm(row('arac',m,g,code,t)) for m in (8,20) for g in ('ornek','merkez')] for code,t,n in cases],
        [120,99,103,101,100],22.5,9.0)
start(4,'ÖZDEŞ VE BENZER GİRDİLER','Görev bilgisi görüntüde var mı?','İlk kontrolde aynı 2.000 MNIST görüntüsünün her biri iki görev için birer kez sunuldu. İkinci kontrolde aynı görüntülerin bir kopyası döndürüldü. Her satır iki uzman arasında bir karardır.')
box(126,76,'Aynı görüntü, iki doğru görev   /   Tüm yöntemler %50,00 ± 0,00','“Tek mi çift mi?” ve “5’ten büyük mü?” sorularını görüntüye bakarak ayırmak olanaksızdır. Her çiftte tek tahmin iki etiketten yalnız birini tutturur. Bu sonuç deneyden önce öngörüldü.')
fig(211,'aci_ornek_8.png',260)
angles=[('aci'+str(a),2,str(a)+'°') for a in (45,30,15,5)]
title(487,'Açı farkına göre doğruluk   /   M = 8, rastgele örnekler')
comparebox(angles,500,'Açı')
box(629,78,'Şansa yaklaşma eşiği, ölçülen açılar arasında 5°’de aşıldı.','Operatör seçimi 15°’de %61,52, 5°’de %52,17 aldı. Deney öncesi eşiğimiz %60’tı. İki açı arasını taramadık. 5°’de toplu MLP’nin %73,29 alması, girdide hâlâ ayırt edici bilgi bulunduğunu gösteriyor.')
para(734,'Dönüşüm 28 × 28 üzerinde doğrusal enterpolasyonla yapıldı. Girdiler 8 × 8’e indirildi. Döndürme nedeniyle oluşan kenar veya enterpolasyon izleri de ölçümü etkileyebilir. Her yöntemde iki görev için aynı görüntü kimlikleri kullanıldı.',9.6,13.8,limit=781)

start(5,'GÖREV SAYISI VE VERİ MİKTARI','Beş kaynağa ve 50 uzmana geçiş','İlk 15 görevden sonra KMNIST’in 10 karakteri tek tek geldi. EMNIST Letters A–X ayrı görevler, Y ve Z aynı görev oldu. Aşağıdaki üç durak aynı 50 görevlik deneyden alındı.')
fig(121,'olcek_ornek_8.png',251)
scales=[('olcek',i,str(i)+' görev') for i in [15,30,50]]
title(393,'Ölçeklenme   /   M = 8, rastgele örnekler')
comparebox(scales,407,'Adım')
para(512,'Görev sayısı, kaynak ve görev başına sınıf sayısı birlikte değişiyor. Eğri bu üç etkiden yalnızca birine bağlanamaz. MLP baştan 50 çıkış ayırdığı için 15. adımın ağ sonuçları ana tablodan farklı olabilir.',9.4,13.2,limit=554)
few=[('az20',15,'20 örnek'),('az50',15,'50 örnek'),('ana',15,'Tüm eğitim')]
title(579,'Her görevde eğitim havuzunu kısıtlarsak   /   M = 8')
comparebox(few,592,'Eğitim')
para(700,'Her görev için eğitim havuzu 20 veya 50 örnekle, ayrı doğrulama havuzu 5 veya 12 örnekle sınırlandı. Yirmi eğitim örneğinden 20 referans saklandığında iki temsil de tüm noktaları kapsar. Bu koşulda bellek tasarrufu yoktur.',9.6,13.8,limit=760)
para(769,'Her iki deneyde de önceki görevlerin testleri her aşamada yeniden ölçüldü.',9.3,13,limit=784)

start(6,'GÖRÜNTÜ KOŞULLARI','Girdi değişince karar ne kadar korunuyor?','Eğitim ve seçim temiz görüntülerle yapıldı. Gürültü, parlaklık ve kaydırma ayrı testlerdir. Son satırda eğitim, doğrulama ve test birlikte 28 × 28 çözünürlüğe geçirildi.')
noises=[('ana',15,'Temiz 8 × 8'),('gurultu',15,'Gürültü'),('parlak',15,'Parlaklık'),('kayma',15,'Sağa 1 piksel'),('buyuk',15,'28 × 28')]
title(132,'Son adım doğruluğu (%)   /   M = 8, rastgele örnekler')
comparebox(noises,147)
changes={s:row('arac',8,'ornek',s).A_ort-row('arac').A_ort for s in ['gurultu','parlak','kayma']}
para(301,'Temiz teste göre operatör seçiminin değişimi gürültüde '+signed(changes['gurultu'])+', parlaklıkta '+signed(changes['parlak'])+' ve kaydırmada '+signed(changes['kayma'])+' puan. Gürültü standart sapması 0,15 ve parlaklık artışı 0,20. Değerler [0,1] aralığına kırpıldı. Sağa ötelemede boşalan sütun sıfırla dolduruldu.',9.6,13.5,limit=350)
title(382,'Aynı seçici, dört farklı referans düzeni   /   Doğruluk (%)')
allcases=[('ayni',2,'Özdeş')]+angles+scales+few[:2]+noises[1:]
reps(allcases,395)
para(754,'28 × 28’de 8 örnekle 94.080 referans değeri gerekir. MLP 76.815 parametre taşır. Optdigits pikselleri büyütüldü. Bu işlem ek ayrıntı sağlamaz.',9.4,13.2,limit=789)

start(7,'YÖNTEM VE SINIRLAR','Hangi bilgiye ne zaman izin verildi?','Tahmin tek bir görüntüden üretilir. Eğitimde görev kimliği bilinir. Test doğruları yalnızca karar verildikten sonra hesaplanır. Uzman ağların sınıf tahmini ölçülmedi.')
title(133,'Bir görev geldiğinde')
para(155,'Görev içinden M gerçek örnek yerine koymadan seçilir. Eski görevlerin M referansının her biri sorgu olur. Kendisiyle arasındaki uzaklık sonsuza çevrilir. Aynı görevin diğer M−1 referansı kalır. Yeni görevden en çok M ayrı doğrulama örneği eklenir. Görevlerin oyları eşit ağırlıktadır.',10,14.4,limit=215)
para(224,'Her işlemde görüntünün en yakın görev referansına uzaklığı, tipik görev içi uzaklığa bölünür. Bu ölçek yalnız referanslardan tekrar hesaplanır. 40 tekli, 780 ikili ve 9.880 üçlü işlem grubunun doğruları sayılır. Eşitlikte önce az işlem, ardından listedeki ilk grup seçilir. Tahminde en küçük toplam uzaklık kazanır.',10,14.4,limit=288)
title(309,'Hangi maliyetleri karşılaştırıyoruz?')
para(331,'Sekiz örnekte yönlendirici 7.680 değer ve son adımda üç işlem kimliği saklar. Aynı tekrar örneklerini kullanan sıralı MLP ayrıca 7.695 parametre taşır. Toplu MLP tüm eğitim verisine erişir. Geçmişle seçim kıyasının ayrı dönüşüm önbelleği bellek.csv içinde gösterilir. Sayı adedi, bayt veya en yüksek RAM tüketimi değildir.',10,14.4,limit=397)
para(409,'MLP’lerde 96 ReLU birimi, 16 eğitim turu, Adam ve 0,003 öğrenme hızı var. Otokodlayıcılarda 16 ReLU birimi, doğrusal çıkış ve 20 tur var. Tekrarda önceki her saklı görüntü her turda bir kez kullanılır. Daha dengeli örnekleme ve farklı mimariler sonucu değiştirebilir.',10,14.4,limit=474)
title(494,'Yorum sınırları')
para(516,'Optdigits’in ayrı test bölümü korundu. MNIST ve Fashion-MNIST’in 10.000’er görüntülük test havuzları kendi içinde eğitim, doğrulama ve sınamaya bölündü. Bu sonuçlar standart kıyas puanları değildir. Önceden incelenen veri, tek görev sırası ve üç rastgele başlangıç kullanıldı. Çok sayıda kombinasyon az doğrulama örneğine uyum sağlayabilir.',10,14.4,limit=597)
box(605,86,'Sonraki araştırma sorusu','Kümeleme kullanmadan, saklanan örnekleri daha temsil edici seçebilir miyiz? Yeni bir veri ayrımında M’yi sabit tutup, seçim kuralını önceden belirlemek ve sonraki görevler geldiğinde aynı yöntemi izlemek bu soruyu sınar.')
title(718,'Dayanaklar ve tekrar')
para(738,'Rios ve Itti (2020), Lifelong Learning Without a Task Oracle. Aljundi, Chakravarty ve Tuytelaars (CVPR 2017), Expert Gate. Buradaki kapı sade bir uyarlamadır. Kaynak bağlantıları README.md’de, ölçüm kuralları OLCUM.md’de ve sayısal denetimler denetle.py içindedir.',9.1,12.7,limit=784)
p.save()
