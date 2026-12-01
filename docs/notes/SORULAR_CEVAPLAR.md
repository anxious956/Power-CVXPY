# Sorular ve cevaplar

Proje hakkında sorulan sorular ve sade cevapları. Her cevap repodaki kayda (commit geçmişi,
`docs/PLAN.md`, `REVIEW.md`, `results/`) dayanır; kaynak her cevabın sonunda yazılı.

---

## 1. Hedefimiz ML ile koruma sistemi yapmaktı da, istediğimiz doğruluğu alamayınca mı CVXPY'ye geçtik?

**Hayır, sıra tam tersi.** Proje CVXPY ile başladı, ML sonradan eklendi. İkisi birbirinin yerine
geçen iki yöntem de değil, farklı işler yapıyorlar.

**Projenin asıl fikri (baştan beri):** Prof. Taylor'ın yöntemi. İnvertörlü şebekelerde klasik
mesafe rölesi arızayı iyi göremiyor, çünkü invertör arıza akımını sınırlıyor. Taylor'ın önerisi:
arıza anında invertöre küçük, **bilerek tasarlanmış bir sinyal** (yardımcı sinyal, δ) enjekte
ettirmek. Bu sinyal, röledeki ölçümü "hat içi arıza" ile "hat dışı arıza" arasında ayırt edilebilir
hale getirecek şekilde seçiliyor.

**CVXPY'nin rolü:** bu sinyali **tasarlamak**. "Hangi δ'yı enjekte edersem, ölçüm hataları ve
bilinmeyenler ne olursa olsun, her hat içi arıza her hat dışı arızadan ayrılır?" sorusu bir
optimizasyon problemi. CVXPY bunu çözüyor ve cevabı bir **garanti** olarak veriyor, deneme yanılma
olarak değil. Taylor'ın yöntemini diğerlerinden ayıran şey de bu garanti.

**ML'in rolü:** kararı vermek. Röleye gelen dalga şeklinden "açayım mı, açmayayım mı" demek. İki
yerde kullanıldı:
- sentetik veride "yardımcı sinyal öğrenen bir dedektöre yardım ediyor mu?" sorusu için;
- gerçek EMT verisinde (EvEMTBench) "öğrenen model klasik zone-1 kuralından iyi mi?" sorusu için.

**Zaman sırası (commit geçmişi, 16–17 Eylül 2026):**
1. İlk commit: yardımcı sinyal tasarım aracı (CVXPY), sonuçlar, plan, okuma listesi.
2. Sonra: dalga şekli üreteci ve ilk dedektör karşılaştırması (ML dahil).
3. Sonra: üç baralı hat içi / hat dışı modeli, gerçek EMT verisi, ML ile zone-1 kuralının adil
   karşılaştırması.
4. Sonra: bağımsız teknik inceleme (REVIEW.md) ve düzeltmeler.

**"Doğruluk alamadık" kısmı nereden geliyor olabilir?** İnceleme, ML'in ilk görünen üstünlüğünün
bir kısmının yapay olduğunu buldu:
- CV'de aynı simülasyonun kardeşleri hem eğitimde hem testte vardı (sızıntı);
- yeniden örnekleme arızayı 1 ms geriye sızdırıyordu;
- karşılaştırılan kural, standart röle özelliklerinden (yön elemanı, DC filtresi) yoksundu.

Bunlar düzeltilince ML hâlâ iyi ama "kuraldan açıkça üstün" iddiası daraldı. Bu, CVXPY'ye geçmenin
nedeni değil; CVXPY zaten projenin başından beri ana araçtı.

**Bugünkü durum, tek cümleyle:** CVXPY tasarım aracı iki baralı model içinde gerçek bir garanti
veriyor (ötesinde henüz değil). ML tarafında ise adapt_grid verisinde bir CNN, klasik tek uçlu
kuralın göremediği yüksek dirençli arızaların çoğunu sıfır yanlış açmayla yakalıyor: A rölesinde
açıkça, B rölesinde bölme kuralına bağlı olarak.

*Kaynak: `git log` (ilk commit 49541d4, "auxiliary-signal design toy"), `docs/PLAN.md` ("The
one-sentence version", WP1 ve WP3), `REVIEW.md` §1.*

---

## 2. CVXPY nedir, basitçe?

**CVXPY**, Python'da **optimizasyon problemi** çözmeye yarayan bir kütüphane. Optimizasyon, "kurallara
uyan seçenekler arasından en iyisini bul" demek.

**Nasıl çalışır:** CVXPY'ye üç şey yazılır:
1. **Değişken:** neyi seçeceğiz? Bizde enjekte edilecek sinyal δ.
2. **Amaç:** neyi en iyi yapmak istiyoruz? Bizde δ olabildiğince küçük olsun.
3. **Kısıtlar:** hangi kurallar sağlanmalı? Bizde her hat içi arıza her hat dışı arızadan ayrılsın,
   invertör akım limitini aşmasın.

CVXPY bunu standart bir forma çevirip bir çözücüye verir ve cevabı döndürür. Denklemi biz yazarız,
çözme işini o yapar.

**Benzetme:** navigasyon uygulaması. "Buradan şuraya git, paralı yol kullanma, en kısa yol olsun"
denir, o da rotayı bulur. CVXPY aynısını matematik problemleri için yapar.

**"Konveks" neden önemli:** CVX, konveks'ten gelir. Konveks problem çanak şeklindedir, tek bir dibi
vardır. Çözücü o dibi bulduğunda bunun **gerçekten en iyi cevap olduğunu kanıtlayabilir**: "daha iyisi
yok" ya da "bu kurallarla hiçbir çözüm yok" diyebilir. Taylor'ın yöntemine **garanti** dedirten budur.
ML modeli ise yalnızca "gördüğüm örneklerde işe yaradı" der, kanıt vermez.

**Projede ne yapıyor:** "Ölçüm hataları, yük durumu ve arıza direnci belirli aralıklarda ne olursa
olsun, röle hat içi ile hat dışı arızayı ayırt edebilsin. Bunun için gereken en küçük sinyal ne?"
sorusunu çözüyor.

**Dürüstlük notu:** problemin tamamı tam konveks değil. İlk yayımlanan çözümler bu yüzden "yerel" çıktı
(0.514 pu bulundu, gerçek en iyi değer 0.504 pu). İnceleme bunu global bir çözümle düzeltti, ayrıca
problemin δ'ya göre doğrusal bir parçası olduğunu gösterdi ve bununla ε = 0.16'da "hiçbir sinyal işe
yaramaz" sonucunu kesin olarak kanıtladı. Yani garanti mümkün, ama doğru kurulmuş bir problemle.

*Kaynak: `src/aux_model.py`, `src/aux_signal_toy.py` (tasarım aracı), `results/DESIGN.md` §2.1
(konvekslik sertifikası), `REVIEW.md` §1 madde 6 (0.514 → 0.504).*

---

## 3. CVXPY güç sistemlerine özgü bir şey mi?

**Hayır, genel amaçlı bir matematik aracı.** Stanford'da geliştirildi (Steven Diamond ve Stephen Boyd,
2016), açık kaynak ve ücretsiz.

**Başka alanlarda nerede kullanılıyor:**
- **Finans:** portföy optimizasyonu (riski sınırda tutarak getiriyi en yükseğe çıkaran dağılım).
- **Kontrol ve robotik:** model öngörülü kontrol (MPC), örneğin bir dronun ya da otonom aracın bir
  sonraki hareketi.
- **Makine öğrenmesi:** lasso regresyon, SVM gibi klasik modellerin eğitimi aslında konveks
  optimizasyon.
- **Sinyal işleme:** gürültülü sinyali temizlemek, eksik veriyi tamamlamak.
- **Lojistik:** kaynak dağıtımı, üretim planlama.
- **Güç sistemleri:** optimal güç akışı, üretim planlaması ve bizim projedeki yardımcı sinyal tasarımı.

**Güce özgü kısım bizim yazdığımız model.** Şebeke denklemlerini, arıza modellerini, ölçüm hatalarını
ve akım limitini biz tarif ediyoruz (`src/aux_model.py`); CVXPY problemi çözen motor. Benzetmeyle:
CVXPY hesap makinesi, formül bizim.

Bu yüzden projenin katkısı "CVXPY kullanmak" değil. Katkı, koruma problemini **doğru** bir optimizasyon
problemine çevirmek: doğru belirsizlik kümeleri, akım limiti problemin içinde, doğru hata modeli.
İncelemede bulunan hataların çoğu bu çeviri adımındaydı, CVXPY'de değil.

*Kaynak: Diamond & Boyd, "CVXPY: A Python-Embedded Modeling Language for Convex Optimization", JMLR
17(83), 2016; `src/aux_model.py`; `results/DESIGN.md` §5.*

---

## 4. Girdimiz ne, CVXPY'ye tam olarak ne soruyoruz?

**Soru:** "Hat içi arızada rölenin görebileceği ölçümler ile hat dışı arızada görebileceği ölçümler hiçbir
koşulda üst üste binmesin. Bunun için invertöre eklettirmem gereken **en küçük** sinyal ne?"

**Girdiler:**
1. **Şebeke modeli:** iki baralı basit şebeke. Röle L barasında, bir hat, karşıda R barası. Hat
   empedansları, uçlardaki kaynaklar (senkron generatör = gerilim kaynağı, invertör = akım kaynağı) ve
   yük tarif edilir (`src/aux_model.py`).
2. **Belirsizlik aralıkları:** kesin bilinmeyen şeyler ve ne kadar oynayabilecekleri:
   - generatör gerilimi: ±5 % büyüklük, ±5° açı;
   - invertör akımı: ±0.15 pu büyüklük, yaklaşık ±17° açı;
   - ölçüm hatası ε (eski modelde tek bir kutu; yeni modelde VT/CT kanalı başına ayrı hata);
   - invertör akım limiti (1.2 pu, ya da belirsiz kabul edilirse 1.1–2.1 pu).
3. **Ayırt edilecek durumlar:** arıza türü (faz-toprak, faz-faz), hattaki yeri (%15–%95) ve arıza
   direnci (0'dan en büyük değere). Bunlar iki grup oluşturur: "açılmalı" (hat içi arıza) ve
   "açılmamalı" (hat dışı arıza ya da normal çalışma).

Rölenin ölçtüğü şey: L barasındaki gerilim ve akımın pozitif, negatif ve sıfır bileşenleri (altı
kompleks sayı).

**Çıktı:**
- ya bir sinyal δ, yani bir büyüklük ve bir açı (örneğin "0.28 pu, şu açıyla");
- ya da kanıtlı bir "imkânsız": "bu aralıklarda hiçbir sinyal işe yaramaz" (ε = 0.16'daki sonuç).

**Benzetme:** her arıza durumu için rölenin görebileceği ölçümler bir **bulut** oluşturur; belirsizlik
yüzünden tek bir nokta değil, bir alandır. "Açılmalı" bulutlarıyla "açılmamalı" bulutları üst üste
biniyorsa röle ayıramaz. δ bu bulutları kaydırır. Sorulan: bulutları her durumda ayıran **en küçük
itme** ne?

**Neden "en küçük":** sinyal invertörün akım kapasitesinden yer ve şebekeyi rahatsız eder, gereğinden
büyük olmamalı.

*Kaynak: `src/aux_model.py` (`Params`, `solve`, `affine_model`, `separated_lp`),
`src/review/tac25_design.py` (akım limiti), `src/review/tac25_channels.py` (kanal başına hata).*

---

## 5. CVXPY'ye bir formül mü yazıyoruz? Kütüphane neyi nasıl seçiyor?

**Formül yazıyoruz, ama tek bir formül değil: bir problem tarifi.** Tasarım aracındaki gerçek kod
(`src/aux_signal_toy.py`), sadeleştirilmiş ve açıklamalı:

```python
d = cp.Variable(2)                                  # seçilecek şey: δ'nın iki sayısı (gerçel + sanal)
cons = [ayrilma_payi(ariza, d) >= gereken_pay       # kural: her arıza için bulutlar arası pay yeterli
        for ariza in arizalar]
prob = cp.Problem(cp.Minimize(cp.sum_squares(d)),   # amaç: |δ|² en küçük
                  cons)
prob.solve(solver=cp.CLARABEL)                      # çöz
```

Dört satır: **değişken, kurallar, amaç, çöz.** Nasıl seçileceğini biz söylemiyoruz; sadece neyin
istendiğini söylüyoruz.

**Kütüphane nasıl seçiyor:** tahmin etmiyor, rastgele denemiyor:
1. **Kontrol:** problemin konveks (çanak şeklinde) olup olmadığını kurallarla denetler. Değilse
   reddeder: "bunu garantili çözemem."
2. **Çeviri:** problemi çözücülerin anladığı standart matris formuna çevirir.
3. **Çözücü (CLARABEL):** izin verilen bölgenin içinden başlar, her adımda amacı biraz daha iyileştiren
   yöne kurallardan çıkmadan ilerler, daha fazla iyileşemeyince durur. Problem konveks olduğu için bu
   nokta kesinlikle en iyisidir. Çözücü bunun kanıtını da verir: "bundan iyisi yok" ya da "hiçbir
   çözüm yok".

**İnce nokta:** bizim tam problemimiz tek bir çanak değil. İçinde iki bilinmeyen çarpılıyor: sinyal δ
ve bulutların hangi yönden ayrılacağı (λ). Kod ikisini **sırayla** çözer: δ'yı sabitleyip en iyi yönü
bulur (konveks), yönü sabitleyip en küçük δ'yı bulur (konveks), tekrarlar. Her adım garantili, ama bu
sıralı yöntem en iyi sonuca varacağını garanti etmez. İlk yayımlanan 0.514 pu'nun gerçek en iyi değer
0.504 pu'dan kötü çıkması bu yüzdendir; inceleme global bir çözümle düzeltti.

*Kaynak: `src/aux_signal_toy.py` (Part 2, "Farkas-dual alternating optimization"), `REVIEW.md` H15.*

---

## 6. Gittiğimiz yön kötü mü, anlamsız bir şey mi yapıyoruz?

**[Tarihsel cevap, 27 Eyl 2026; güncel durum için Soru 42, docs/STEP3.md (adım 3 tamamlandı, REVIEW.md §7 satır 51–55) ve docs/I2_DIRECTION.md (satır 56–59).]**

**Hayır, anlamsız değil.** Ama şu anki sonuçlar projenin **asıl sorusunu henüz cevaplamıyor**.

**Neden anlamlı:**
1. **Boşluk gerçek.** Sandia raporu (SAND2024-04848), grid-forming invertörlerin korumaya etkisi için
   sekiz koruma fonksiyonunun altısında "literatür bulunamadı" diyor. Yardımcı sinyal fikri ML
   literatüründeki ~600 referansın hiçbirinde geçmiyor. Taylor'ın yöntemi bu alanda **garanti** veren
   tek yöntem.
2. **Sağlam sonuçlar var:**
   - **Tasarım aracı** artık doğru kurulmuş: akım limiti problemin içinde, "imkânsız" sonucu kanıtlı.
   - **Yeni mekanizma:** IEEE 2800'e uyan bir invertör enjekte edilen sinyali 3–17 kat yutuyor. Bu,
     yöntemin pratikte çalışıp çalışmayacağını doğrudan etkiliyor ve hata modelinden bağımsız.
   - **ML'de gerçek bir niş:** tek uçlu klasik rölenin göremediği yüksek dirençli arızaları CNN iletişim
     olmadan, sıfır yanlış açmayla yakalıyor (A rölesinde açıkça).
   - **Değerlendirme protokolü:** veri sızıntısı, yanlış eşik noktası gibi tuzakları gösteren titiz bir
     yöntem; tek başına yayınlanabilir bir katkı.

**Neden henüz yeterli değil:**
1. **Asıl hedef test edilmedi.** Proje invertör ağırlıklı şebekeler hakkında, ama bütün gerçek veride
   invertörler kısa devre gücünün %0.14'ü. Hiçbir veri setinde enjekte edilmiş sinyal yok.
2. **Tasarım aracı yalnızca iki baralı modelde.** Taylor'ın 14 baralı örneği henüz tekrarlanmadı.
3. **İki bulgu yöntemin gerekliliğini sorgulatıyor:**
   - ölçüm hatası doğru modellenince (kanal başına) basit durumda **hiç sinyale gerek kalmıyor**;
   - standart invertörler sinyali yutuyor.

   Bunlar kötü haber değil, önemli bilgi; ama "sinyal şart" demeyi zorlaştırıyor.

**Öneri: yön doğru, odak daraltılmalı.**
1. Taylor'ın 14 baralı örneğini tekrarlamak (güvenilirlik için şart).
2. İnvertör ağırlıklı bir model bulmak: Taylor'ın kullandığı grid-forming invertörlü Simulink 14 baralı
   modeli (Baeckeland, Yang & Seo, IEEE TPWRS 2026) kendisinden istemek. Planın en başında da bu
   yazıyordu; asıl soruya ancak onunla cevap verilebilir.
3. Makalede yalnızca bugün kanıtlanabileni iddia etmek: değerlendirme protokolü, klasik röle
   karşılaştırması, doğru kurulmuş tasarım aracı, adapt_grid'deki niş. "Yardımcı sinyal invertörlü
   şebekede işe yarıyor" demek için henüz erken.

**Kısacası:** yanlış bir yola girmedik. Sağlam bir temel attık ve birkaç yanlış iddiayı erken yakaladık.
Asıl sorunun cevabı için bir sonraki adım, doğru şebeke modeline ulaşmak.

*Kaynak: `docs/PLAN.md` ("Why this is defensible", WP2), `REVIEW.md` §1 ve §10 madde 8,
`results/DESIGN.md` §4.1.1 ve §4.4, `results/ADAPTGRID.md` §4–5.*

---

## 7. Şu an çalışan koşuda neyi eğitiyor, neyi test ediyoruz? Kaç epoch?

Koşu: `src/review/rerun_cnn_deterministic.bat` (adapt_grid sonuçlarının deterministik yeniden üretimi).

**Görev:** röle, arıza anından sonraki 20 ms'lik gerilim ve akım ölçümüne bakıp "aç" ya da "açma" der.
- **"Aç" demesi gerekenler:** korunan hattın ilk %85'indeki arızalar (zone-1): A rölesinde 168, B'de 207.
- **"Açma" demesi gerekenler:** hattın dışındaki bütün kısa devreler: A'da 2.888, B'de 2.845.
- **Ayrıca test edilenler:** 5.474 anahtarlama olayı (arıza değil) ve 1.187 başlangıç halindeki arıza.

Veri: adapt_grid-TestGrid110kV, 9.739 EMT simülasyonu. Yük 2.8 kata kadar değişiyor, üç topraklama tipi
var, arıza direnci ve yeri sürekli değişiyor.

**Modeller:** altı dedektör aynı veride. T1 ve T2 klasik röle ayarı (eğitilmez, ayar seçilir);
engineered + LR, gradient boosting, CNN ve bir mesafe tahmincisi öğrenen modeller.

**CNN'in eğitimi (`src/review/q3_inputs.py`, `cnn_scores`):**
- **Girdi:** 24 kanal × 10 zaman adımı: gerilim ve akımın simetrili bileşenleri (V0, V1, V2, I0, I1, I2)
  ve arıza öncesine göre değişimleri, gerçel + sanal kısım, arızadan 2 ms'den 20 ms'ye kadar 2 ms'de bir.
- **Model:** iki evrişim katmanı (32 filtre, çekirdek 3), zamana göre ortalama, dropout 0.2, bir çıkış;
  toplam ~5.500 parametre.
- **Epoch: 40**, sabit, erken durdurma yok. Her epoch'ta ~2.000 eğitim örneği 32'lik gruplarla bir kez
  görülür (~60 adım); bir ağ toplam ~2.400 adım eğitilir.
- **Diğer ayarlar:** Adam, öğrenme hızı 0.002, weight decay 1e-4; hat içi arıza az olduğu için kaybı
  ~14–17 kat ağırlıklı (`pos_weight`: A rölesinde 2888/168, B rölesinde 2845/207).

**Kaç kez eğitiliyor:** veri iki şekilde bölünür: yük seviyesine göre 5 parça × 2 tekrar (10 fold) ve
yük çeyreğine göre 4 fold. Her fold için 5 ağ eğitilir (eşik ve test skoru bunlardan). Bir röle ve bir
front-end için yalnızca CNN'de ~140 eğitim; seed çalışması ve ters yön testiyle birlikte bütün koşuda
1.000'den fazla küçük CNN. Ağ küçük olduğu için her biri birkaç saniye.

**Test:** her fold'da model eğitimde **hiç görmediği** yük seviyelerindeki arızalarla test edilir. Eşik
"eğitimde hiçbir hat dışı arızada açmasın" noktasına kurulur. Ölçülenler:
- **bağımlılık:** hat içi arızaların yüzde kaçında açtı;
- **güvenlik:** hat dışı arızalarda kaç yanlış açma (örneğin 0/2888);
- **ek senaryolar:** ölçüm trafosu hatası farklıyken, başlama anı rölenin kendi tetiklemesinden
  alındığında ve başka bir röleye taşındığında sonuç.

*Kaynak: `src/review/adaptgrid_run.py` (modüller ve protokol), `src/review/q3_inputs.py`
(`seq_traj`, `cnn_scores`), `src/review/zone_cv.py` (`splits`), `results/ADAPTGRID.md` §3.*

---

## 8. Overfitting sorunumuz olmaz, değil mi?

**Olabilir, ama sonuçlarımızı yanıltmıyor.** Bu ikisini ayırmak önemli.

**Overfitting:** model eğitim örneklerini "ezberler"; gördüklerinde çok iyi, görmediklerinde daha kötü.

**Bizde biraz var.** 27 Eylül'deki tanı koşusunda tüm eğitim verisiyle eğitilen ağ, eğitimde gördüğü hat
dışı arızalara en fazla ~0–4 skor verirken görmediği arızalar için gereken eşik 5–20 arasındaydı: ağ
gördüğü örnekleri çok daha net ayırıyor. Bu bir ezber işareti; 40 sabit epoch ve erken durdurmanın
olmaması buna katkı veriyor.

**Neden sonuçları yanıltmıyor:** bütün sayılar modelin **hiç görmediği** veriyle ölçülüyor.
- Test verisi eğitimde de, eşik belirlemede de kullanılmıyor; kod bunu her koşuda kontrol ediyor
  (`adaptgrid_seeds.threshold_provenance`).
- Veri yük seviyesine göre bölünüyor; test edilen yük seviyesi eğitimde yok (loqo'da yükün bütün bir
  çeyreği dışarıda).
- Eşik, eğitim verisi ayrıca bölünerek "görülmemiş" skorlardan kuruluyor, ezberlenmiş skorlardan değil.
- Hiperparametreler test verisine bakılarak ayarlanmadı.

Ezber varsa bedeli raporlanan sayıların içinde. Model daha iyi yapılabilir, ama ölçüm dürüst.

**Asıl risk: tek bir şebekeye aşırı uyum (genelleme).** Bütün eğitim ve test aynı şebekede, aynı
topolojide, 50 Hz'de. İzleri:
- hiçbir dedektör bir röleden diğerine iki yönde birden taşınamıyor; her röle ayrı kalibrasyon istiyor;
- B rölesindeki sonuç bölme kuralına göre 45–84 % arasında oynuyor;
- farklı, özellikle invertör ağırlıklı bir şebekede sonuç bilinmiyor.

Makalede "bu şebeke için geçerli" diye açıkça yazılmalı.

**Eklenebilecek kontroller** (ölçümün dürüstlüğünü değiştirmez, modeli iyileştirebilir): eğitim ve
doğrulama kaybını epoch'a göre çizmek; iç fold'larda erken durdurma denemek.

*Kaynak: `src/review/q3_inputs.py` (`cnn_scores`: 40 epoch, dropout 0.2, weight decay 1e-4),
`src/review/adaptgrid_run.py` (`cnn_foldmean` ve eşik aktarımı ölçümü), `results/ADAPTGRID.md` §4–5.*

---

## 9. Eğitimde overfitting var mı, nasıl bakarız?

**Şu anki koşu bunu doğrudan göstermiyor.** Her ağ 40 epoch eğitiliyor ama epoch'lar boyunca kayıp
kaydedilmiyor; yalnızca sondaki test sonucu yazılıyor.

**Nasıl bakılır (öğrenme eğrisi):** bir fold'da ağı eğitirken **her epoch'ta** iki şey ölçülür:
- **eğitim kaybı:** ağın gördüğü örneklerdeki hatası;
- **doğrulama kaybı:** ağın hiç görmediği bir parçadaki hatası.

İkisi epoch'a göre çizilir:
- ikisi birlikte düşüyorsa model öğreniyor;
- eğitim kaybı düşmeye devam ederken doğrulama kaybı bir noktadan sonra **yükseliyorsa** ezber başlamıştır;
  o durumda 40 epoch fazladır ve erken durdurma gerekir.

**Şu an elimizdeki ipucu:** ağ gördüğü örnekleri görmediklerinden çok daha net ayırıyor, yani biraz ezber
var. Sonuçlar görülmemiş veriyle ölçüldüğü için sayılar yine dürüst (bkz. soru 8).

**Plan:** A ve B rölesinde birkaç fold için epoch başına eğitim ve doğrulama kaybını çizen küçük bir betik
(~10–15 dakika). Büyük koşu bitince çalıştırılacak; aynı anda koşarsa RAM ve GPU'yu paylaşırlar.

**Sonuç (27 Eylül 2026, `src/review/cnn_learning_curve.py`):** A ve B rölesinde 3'er fold, 120 epoch. Betikteki
ağ 40. epoch'ta yayımlanan ağla bit düzeyinde aynı (6 fold'un hepsinde).
- **Klasik overfitting yok:** görülmemiş yük seviyelerindeki kayıp eğitim kaybıyla birlikte düşüyor; en
  düşük noktası 71–120. epoch'ta. 40 epoch fazla değil.
- **Asıl sorun kararsız eğitim:** kayıp birkaç epoch'ta bir 10–1000 kat sıçrıyor (hem eğitimde hem testte);
  muhtemel neden öğrenme hızı 0.002 + küçük grup (32) + 14–17 kat sınıf ağırlığı. 40. epoch'taki ağın bir
  sıçramanın içinde olup olmaması şansa bağlı.
- **B'de hafif genelleme farkı:** eğitim kaybı ~1e-4'e inerken görülmemiş veride ~1e-2'de kalıyor (ama
  yükselmiyor); eşik aktarım farkı epoch'tan epoch'a ±10 oynuyor.
- **Anlamı:** B'deki kararsızlığın kaynağı ezber değil, kararsız eğitim ile tek bir en yüksek skora bağlı
  eşiğin birleşimi. İyileştirme (yeni deney, seçim iç fold'larla): daha düşük / azalan öğrenme hızı,
  gradyan kırpma, son epoch'ların ağırlık ortalaması.

*Kaynak: `results/adaptgrid/learning_curve_relayfe_cnn.json` ve `.png`.*

---

## 10. Veri setimizde neler var?

Veri **EvEMTBench**'ten (FAU Erlangen): gerçekçi elektromanyetik geçici rejim (EMT) simülasyonları, yani
rölenin göreceği gerilim ve akım dalga şekilleri. Üç parçası kullanıldı:

| | DoubleLine (benchmark) | TestGrid110kV (benchmark) | **adapt_grid** (şu an kullanılan) |
|---|---|---|---|
| Simülasyon | 1.101 | 2.435 | **9.739** |
| Yük durumu | tek | tek, sabit | **değişken, 210–596 MW (2.8 kat)** |
| Topraklama | tek | tek | **3 tip: rezonans, dirençli, solid** |
| Arıza yeri | %1 / 20 / 50 / 80 / 99 | %1 / 20 / 50 / 80 / 99 | **sürekli, %1–99** |
| Arıza direnci | 1 / 10 / 40 Ω | 1 / 10 / 40 Ω | **sürekli, 0.03–50 Ω (medyan 25 Ω)** |
| Anahtarlama olayı | 24 | 50 | **5.474** |
| Başlama anı | sabit | sabit | **rastgele, dalganın her noktası** |

**adapt_grid'in içeriği** (110 kV, 50 Hz):
- **Kısa devreler:** faz-toprak, faz-faz, faz-faz-toprak, üç faz; şebekenin farklı hat ve baralarında.
- **Anahtarlama olayları:** 5.474 adet, 9 türde. Arıza değiller, röle açmamalı.
- **Başlangıç halindeki (incipient) arızalar:** 1.187 adet.
- **İki röle:** A (MainLn1-2A) ve B (MainLn2-3):
  - hat içi (açmalı): A'da 168, B'de 207 (yalnızca hattın ilk %85'i sayıldığı için az);
  - hat dışı (açmamalı): A'da 2.888, B'de 2.845; alt gruplar: karşı bara, sonraki hat, paralel hat,
    rölenin arkası, diğer.
- **Her simülasyonda:** rölenin gördüğü 3 faz gerilim ve 3 faz akım, saniyede 6.400 örnek, arızadan önce
  ve sonra 100 ms.
- **Etiketler:** arıza türü, yeri, direnci, topraklama, yük seviyesi.

**Güçlü yanları:**
- güvenlik ilk kez sıkı ölçülebiliyor (binlerce hat dışı arıza ve anahtarlama olayı);
- benchmark'taki sızıntı yok: her simülasyon benzersiz, arıza öncesinden sonuç tahmin edilemiyor
  (AUC 0.52).

**Zayıf yanları:**
- **kaynak gücü değişmiyor:** şebeke hep güçlü (SIR ≤ 1.4), zayıf şebeke test edilemiyor;
- **invertörler çok küçük:** kısa devre gücünün %0.14'ü; invertör ağırlıklı şebeke yok;
- **tek topoloji**, yalnızca 50 Hz;
- **ölçüm trafoları ideal**; CT/CVT hataları sonradan modelle ekleniyor;
- **enjekte edilmiş yardımcı sinyal hiçbir simülasyonda yok.**

*Kaynak: `results/ADAPTGRID_FACTS.md`, `results/ADAPTGRID.md` §1–2 ve §5, `results/DATASET_FACTS.md`.*

---

## 11. Train / validation / test düzgün ayrılmış mı?

**Evet.** Kod bunu her koşuda kontrol ediyor; yayımlanan sonuçlarda örtüşme **sıfır**.

**Üç katman:**
1. **Test ↔ eğitim (dış bölme):** veri yük seviyesine göre 20 gruba ayrılır.
   - **grouped:** 5 parça, her seferinde ~4 yük grubu tamamen teste; iki tekrar.
   - **loqo:** yükün bütün bir çeyreği teste; model o yük aralığını hiç görmez. En zor test.
2. **Eğitim ↔ doğrulama (iç bölme, eşik için):** eğitim kısmı yine yük grubuna göre 5'e bölünür. Eşik
   "hiçbir hat dışı arızada açma" noktasına, ağların **görmediği** doğrulama skorlarından kurulur.
3. **Test hiçbir şeye dokunmaz:** eğitimde, eşikte, hiperparametre seçiminde kullanılmaz; en sonda bir
   kez ölçülür.

**Kod kontrolü:** `threshold_provenance` gerçek indeks kümelerine bakar. Yayımlanan sonuçta eşiği
belirleyen satırlardan teste düşen **0**, eşiği belirleyen yük gruplarından teste düşen **0**; iki bölme
şeklinde de.

**Ek güvenceler:**
- adapt_grid'de her simülasyon benzersiz; kopya ya da "kardeş" simülasyon yok (benchmark'taki H22
  sızıntısı burada yok).
- Normalizasyon (CNN kanal ortalama/sapması, LR ölçekleyicisi) yalnızca eğitim verisinden hesaplanır.
- Arıza öncesi pencereden sonuç tahmin edilemiyor (AUC 0.52): gizli kısayol yok.

**Bilinmesi gereken sınırlar (hata değil):**
1. **roc0 / roc1'de eşik test verisinden okunur.** Bilerek "üst sınır" diye raporlanır; gerçekçi sonuç
   **cal0**.
2. **Anahtarlama ve başlangıç arızaları eğitimde hiç yok**, yalnızca test edilir. Ama fold modellerinin
   çoğunluk oyuyla skorlanırlar ve o modellerin çoğu olayın yük seviyesini eğitimde görmüş olabilir; bu
   olaylar için yük ayrımı tam değildir.
3. **grouped'da komşu yük grupları eğitimde kalabilir** (5. grup testte, 4. ve 6. eğitimde); bu yüzden
   grouped nispeten kolay. Gerçek genelleme testi **loqo**.
4. **Ters yön arızaları eğitimdeydi;** 27 Eylül'de held-out olarak ayrıca test edildi.

*Kaynak: `src/review/zone_cv.py` (`splits`), `src/review/common.py` (`grouped_folds`),
`src/review/adaptgrid_seeds.py` (`threshold_provenance`), `results/adaptgrid/seeds_adapt_A_relayfe_cnn.json`,
`results/ADAPTGRID_FACTS.md`.*

---

## 12. Bizim için en uygun veri seti hangisi? Benzer çalışmalar hangi veriyi kullanmış?

**Benzer çalışmalar:** neredeyse hepsi kendi simülasyonunu kurmuş (PSCAD ya da Simulink); hazır bir kamu
veri seti kullanan yok denecek kadar az (okuduğumuz yapay zekâ taraması da bunu yazıyor).

| Çalışma | Veri |
|---|---|
| Taylor 2023 (yöntemin kendisi) | Tek hatlı basit model, statik |
| Taylor 2025 (TAC) | IEEE 14 baralı sistem, statik model |
| Taylor 2026 (erişilebilirlik) | Simulink IEEE 14 baralı model, 5 grid-forming invertör (Baeckeland, Yang & Seo 2026); kamuya açık değil |
| Artımlı negatif sekans yöntemi (rakip) | MATLAB/Simulink topluluk mikro şebekesi |
| Artımlı büyüklük mesafe koruması, GFM ile (rakip) | PSCAD, 220 kV 100 km hat; donanım testi (CHIL) |
| ML ile %100 invertörlü mikro şebeke koruması | PSCAD, 4 baralı mikro şebeke, 420 simülasyon |
| **Hasan, Chakraborty & Wang 2026** (bize en benzeri) | PSCAD'de kendi ürettikleri binlerce EMT simülasyonu, invertör ağırlıklı zayıf şebeke; iletişimsiz, tek uçlu, zone sınıflandırma, SVM; 2.5 çevrimde %97.2 doğruluk |
| FAU grubu (Oelhaf, Kordowich, Jäger) | PROTECT-90 ve EvEMTBench (bizim kullandığımız) |

**Dikkat edilecek iki yeni çalışma:**
1. **Hasan ve ark. 2026** bizim ML nişimizle neredeyse aynı fikir (tek uçlu, iletişimsiz, invertörlü
   şebekede zone kararı). Makalede karşılaştırılmalı. Onlar "%97.2 doğruluk", biz "sıfır yanlış açmada
   bağımlılık" raporluyoruz; bizimki koruma açısından daha sıkı bir ölçüt.
2. **FAU grubunun Ağustos 2026 makalesi** ("A Standardized Framework for Machine Learning in Power System
   Protection") ML koruma çalışmalarının değerlendirilmesi için standart bir çerçeve öneriyor; bizim
   "değerlendirme protokolü" katkımızla örtüşüyor. Atıf yapılıp farkımız gösterilmeli.

**Bizim için en uygun veri:**
1. **Hemen yapılabilir: EvEMTBench adapt_grid CigreMV 20 kV.** Kaynak olarak yalnızca invertör bağlı
   (baraların ~%20'si). "İnvertör ağırlıklı" eksiğimize en yakın hazır veri. Aynı aile ve format, mevcut
   kod neredeyse değişmeden çalışır; lisans gerekmez (~35 GB indirme, bir kerelik önbellek). **Dikkat:**
   şebeke 110 kV'tan trafoyla besleniyor; arıza akımında invertör payı önce ölçülmeli (110 kV'ta %0.14
   çıkmıştı). 20 kV'ta mesafe koruması 110 kV'taki kadar tipik değil.
2. **"Tek şebeke" zayıflığı için: EvEMTBench multigrid 110 kV.** 105 rastgele topoloji; modelin tek
   şebekeyi ezberleyip ezberlemediğini test etmenin en iyi yolu.
3. **Asıl soru (yardımcı sinyal) için değiştirilebilir bir model gerekli;** hiçbir hazır veride
   enjekte edilmiş sinyal yok:
   - **Taylor'dan Baeckeland 14 baralı Simulink modelini istemek** (en iyi seçenek: Taylor'ın kendi
     modeli, grid-forming, akım sınırlayıcısı açık; planda ilk adımdı);
   - **IRTSD (PNNL):** 6 bara, 230/500 kV, %40 invertör, 60 Hz, PSCAD modeli açık; sinyal eklemek
     dokümanda tarif edilmiş. PSCAD Educational lisansı gerekir, her değişiklikte model yeniden
     oturtulmalı;
   - **PNNL T&D test sistemi:** GFL + GFM, IEEE 2800, CCVT modeli; ama GFM kara kutu ve muhtemelen PSCAD
     Professional gerekir.
4. **Yardımcı: PROTECT-90.** İnvertör yok; ölçüm ön işlemesini doğrulamak için iyi.

**Önerilen sıra:** (1) CigreMV 20 kV ile mevcut analizi tekrarlamak (birkaç gün, lisanssız); (2) paralel
olarak Taylor'dan 14 baralı modeli istemek.

*Kaynak: `papers/notes/D_ml_and_datasets.md` (§12–20, PSCAD lisansı), `papers/notes/A_taylor_line.md`,
`papers/notes/C_competing_methods.md`, `papers/notes/F_taylor_tac_and_gfm_model.md`; Hasan, Chakraborty &
Wang, IJEPES 181 (2026) 112007; Oelhaf ve ark., arXiv:2608.20181 (2026).*

---

## 13. Hasan ve ark. (2026) ile FAU çerçevesi (2026) hangi yöntemleri kullanıyor? Bizimle aynı mı, daha mı iyi?

**Kısa cevap:** biri aynı problemi farklı yöntemle çözüyor, öteki bizimkine benzer bir değerlendirme
çerçevesi öneriyor. Hiçbiri toptan daha iyi değil; ikisinin de bizde olmayan güçlü yanları var.

### Hasan, Chakraborty & Wang 2026 (NREL), IJEPES 181, 112007

**Ne yapmışlar:**
- **Şebeke:** gerçek bir 60 Hz şebekenin iki baralı eşdeğeri, 57 kV hat. Bir uçta güçlü generatör
  şebekesi, **rölenin olduğu uçta 14 MVA grid-forming batarya invertörü** (üretici kara kutu modeli).
- **Veri:** PSCAD'de 2.970 simülasyon; 11 arıza tipi, 26 sabit konum (8'i ters yön), 11 sabit arıza
  direnci **yalnızca 0–10 Ω**, 3 yük durumu.
- **Yöntem:** 4 aşamalı **doğrusal SVM** (arıza var mı + yön; tip; zone 1/2; konum), her aşama için elle
  tasarlanmış öznitelikler (simetrili bileşenler vb.), 3 çevrimlik pencere.
- **Bölme:** rastgele %70 eğitim / %30 test.
- **Sonuç:** "%97.2 genel doğruluk". Tespit, yön, tip %100; **zone kararı faz-faz arızalarda %78, üç
  fazlıda %88**; karar 2–2.5 çevrimde.
- **Güvenlik testi:** gerilim çökmesi, generatör kaybı, invertör güç değişimi (birkaç senaryo); çok derin
  bir gerilim çökmesinde 1 yanlış açma.

**Bizden iyi oldukları yerler:**
1. **Fizik:** röle ucunda gerçekten grid-forming invertör var (bizde invertör payı %0.14); bizim en büyük
   eksiğimiz onlarda var.
2. **Uçtan uca test:** röle modeli simülasyonun içinde (co-simulation), karar süresi ölçülmüş.
3. **Tam röle:** yön, tip, zone ve konum birlikte; doğrusal SVM basit, yorumlanabilir, donanıma kolay.
4. **60 Hz.**

**Bizim güçlü olduğumuz yerler:**
1. **Değerlendirme sıkılığı:** "%97.2" dört aşamanın doğruluk **ortalaması**; kolay aşamalar (%100) zor
   aşamayı (zone, %78) gizliyor. Biz **sıfır yanlış açma eşiğinde bağımlılık** ölçüyoruz, binlerce hat
   dışı arızada güven sınırlarıyla.
2. **Sızıntı riski:** rastgele 70/30 bölme ve sabit bir konum/direnç ızgarası; test örneğinin komşusu
   büyük ihtimalle eğitimde. Kendi benchmark'ımızda bu sorunu (H22) bulup düzelttik; FAU çerçevesi de
   bunu açıkça yasaklıyor.
3. **Veri çeşitliliği:** 9.739 simülasyon (onlarda 2.970); sürekli değişen yük (onlarda 3 durum); 3
   topraklama tipi (onlarda solid); rastgele arıza anı; 5.474 anahtarlama olayıyla güvenlik testi
   (onlarda anahtarlama, kondansatör, inrush yok).
4. **Yüksek arıza direnci:** onlar "10 Ω üstü tek uçlu ölçümle yapılamaz, iletişim gerekir" diyor ve 10
   Ω'da kesiyor. Bizim nişimiz tam orası (medyan 22–24 Ω, klasik rölenin göremediği arızalar, iletişimsiz,
   sıfır yanlış açma). **Ama adil olmak gerekirse:** bizim şebeke güçlü ve generatör ağırlıklı, onlarınki
   röle ucunda zayıf ve invertörlü; bizim yüksek direnç sonucumuz onların şebekesinde tutmayabilir. İki
   iddia aynı fiziği test etmiyor.
5. **Klasik röleyle karşılaştırma:** biz aynı veride ayarlanabilir klasik rölelerle karşılaştırıyoruz
   (R2, T1/T2, 67N/67Q, iki uçlu 32P/32Q); onlarda aynı veride klasik röle sonucu görmedim.

**Sonuç:** fizik tarafında onlar, değerlendirme ve veri tarafında biz öndeyiz. Makale konumu: "benzer tek
uçlu fikir; biz protection-grade eşikte, çok daha büyük ve çeşitli veride, sızıntısız ve güven
sınırlarıyla ölçüyoruz; eksiğimiz invertör ağırlıklı fizik."

### Oelhaf ve ark. 2026 (FAU), "A Standardized Framework for Machine Learning in Power System Protection", arXiv:2608.20181

**Ne öneriyorlar:** ML koruma çalışmalarında raporlanması gereken 7 boyut: görev tanımı, fiziksel kapsam,
ölçümler, zamanlama/pencere, etiketleme, eğitim/doğrulama protokolü, çıktılar. PROTECT-90 üzerinde
(invertörsüz 90 kV hat) gösteriyorlar; sınıflandırma ve konum tahmini yapıyorlar, zone/trip kararı değil.

**Bizimle ortak:** simülasyon bazında gruplanmış bölme; ön işlemenin yalnızca eğitim verisinden
hesaplanması; hiperparametrelerin teste bakmadan seçilmesi; klasik yöntemle karşılaştırma; ölçüm
bozulmasına dayanıklılık; belirsizliğin kaynağını raporlamak (fold, seed).

**Onlarda olup bizde eksik:** gerçek donanımda karar süresi (latency) ölçümü; "hangi ölçümler varsa sonuç
ne olur" analizinin sistematik yapılması.

**Bizde olup onlarda olmayan** (onların "gelecek çalışma" dediği): hat dışı arızalarda sınıf bazlı
güvenlik ölçümü ve binom güven sınırları; sıfır yanlış açma eşiği ve fold dışı kalibrasyon; ters yön
arızaları ve yön elemanı; kopya/kardeş simülasyonların ayıklanması; invertörlü şebeke.

**Sonuç:** tamamlayıcı. Ama "değerlendirme protokolü bizim katkımız" iddiasının genel kısmını bu makale
kapsıyor. İddia daraltılmalı: bizim katkımız çerçevenin **korumaya özgü güvenlik kısmı** (sıfır yanlış
açma eşiği, hat dışı ve ters yön arızalarında sınıf bazlı güvenlik, fold dışı eşik). Onlara atıf yapıp
"onların gelecek çalışma dediği şeyi yaptık" diye konumlamak hem dürüst hem güçlü.

*Kaynak: Hasan, Chakraborty & Wang, "End-To-End Decentralized Transmission Line Protection in
IBR-Dominated Weak Grids Using Interpretable Data-Driven Methods", IJEPES 181 (2026) 112007 (OSTI
3577322), §3.1–3.2, §5.4, §7; Oelhaf ve ark., arXiv:2608.20181 (2026).*

---

## 14. Baktığımız makalelerin veri setleri açık kaynak mı?

**Çoğu değil.** Açık olanlar yalnızca veri seti yayınlamak için yapılmış çalışmalar; yöntem makalelerinin
hiçbiri verisini paylaşmamış.

**Açık olanlar:**

| Kaynak | Ne paylaşılmış | Lisans |
|---|---|---|
| **EvEMTBench** (bizim kullandığımız) | Bütün veri (11 dosya, ~615 GB) | İndirilebilir, ama **lisans belirtilmemiş, DOI yok**: kullanıp atıf yapabiliriz, verinin kendisini dağıtmamalıyız |
| **PROTECT-90** | Bütün veri, 9.022 simülasyon | **CC BY 4.0** (Zenodo) |
| **IRTSD** (PNNL) | Veri (5.500 olay, 30 GB) + PSCAD modeli + otomasyon betikleri | **CC BY 4.0** |
| **PNNL T&D test sistemi** | PSCAD modeli + 3 örnek (olay verisi yok) | Açık erişim; GFM invertörü kara kutu |

**Açık olmayanlar:**

| Çalışma | Durum |
|---|---|
| **Hasan ve ark. 2026** (bize en benzeri) | Makalede: *"The data that has been used is confidential."* Gerçek şebeke ve üretici invertör modeli; gizli |
| **Taylor 2023 / 2025** | Veri gerekmiyor: örnekler makalede bütün sayılarıyla verilmiş, yeniden kurulabilir; kod paylaşılmamış |
| **Taylor 2026 (Baeckeland 14 baralı Simulink modeli)** | Şebeke verisi standart IEEE 14 bara (açık); **invertör modelleri yazarlarda**, istenmesi gerekiyor |
| **Beikbabaei 2024** (ML, %100 invertörlü mikro şebeke) | Veri, model ya da kod paylaşımı yok |
| **Johansson ve ark. 2026** (artımlı büyüklük mesafe koruması + GFM) | Paylaşım yok (PSCAD'de yüzlerce koşu, yayınlanmamış) |
| **Georgia Tech gecikme çalışması** | Hiçbir şey paylaşılmamış; ticari simülatör |
| **FAU karşılaştırma ve çerçeve makaleleri** | Kendi verileri yok; PROTECT-90 kullanıyorlar (açık) |

**Bizim için anlamı:**
1. **Tekrarlanabilirlik avantajımız.** En benzer çalışma (Hasan) gizli veri kullanıyor, sonucu kontrol
   edilemez. Biz herkesin indirebildiği veri ve açık kodla çalışıyoruz; makalede vurgulanmalı.
2. **Hasan'ın sonucu tekrarlanamaz, ama yöntemi bizim veriye uygulanabilir.** Doğrusal SVM ve aşamalı yapı
   kolay kurulur; aynı veride iki yöntemi karşılaştırmak adil ve güçlü olur.
3. **EvEMTBench lisans belirsizliği:** kodumuzu ve sonuç dosyalarımızı paylaşabiliriz, ham veriyi repoya
   koymamalıyız (koymuyoruz); makalede indirme bağlantısı yeterli.
4. **İnvertör ağırlıklı ve sinyal enjekte edilebilir açık tek seçenek IRTSD** (PSCAD lisansı gerekir);
   Taylor'ın modeli ancak isteyerek alınabilir.

*Kaynak: `papers/notes/D_ml_and_datasets.md` (karşılaştırma tablosu, §15–20), `papers/notes/F_taylor_tac_and_gfm_model.md`
(BYS26), Hasan ve ark. 2026 "Data availability" bölümü; Beikbabaei ve ark. (arXiv:2405.07310) ve
Johansson ve ark. (arXiv:2604.10129) metinlerinde paylaşım ifadesi bulunmadı.*

---

## 15. Onlardaki güçlü yanları kendimize ders olarak alamaz mıyız?

**Alabiliriz; çoğu zor değil.**

**Hızlı kazanımlar (birkaç saat):**
1. **Hasan'ın yöntemini bizim veride denemek:** kendi özniteliklerimizle doğrusal SVM'i ekstra model olarak
   eklemek. Gizli verili bir çalışmayla aynı veride adil karşılaştırma.
2. **Karar süresini ölçmek (FAU):** CNN'in bir kararı kaç mikrosaniyede verdiği (CPU). "Gerçek zamanlı
   rölede çalışır mı?" sorusuna sayıyla cevap; ağ küçük olduğu için büyük ihtimalle bizim lehimize.
3. **Makaleyi FAU'nun 7 boyutuna göre yapılandırmak:** yazım işi; standarda uyduğumuzu gösterir.

**Orta vadeli (birkaç gün):**
4. **Gerçek röle gibi sürekli karar (Hasan):** şu an tek bir pencere (arızadan 20 ms sonra) veriliyor;
   gerçek röle her an karar verir. Kayıt boyunca pencereyi kaydırıp modelin **ilk ne zaman açtığını** ve
   arıza öncesinde yanlışlıkla açıp açmadığını ölçmek. Hasan'ın uçtan uca testine en yakın şey, PSCAD
   gerektirmeden. En değerli madde.
5. **Karar süresi taraması:** 10, 15, 20, 30, 40 ms. "Ne kadar beklersek ne kadar kazanırız" eğrisi;
   Hasan 2–2.5 çevrim (33–42 ms), biz 1 çevrim (20 ms). Aynı eksende karşılaştırma.
6. **Eksik ölçümle performans (FAU):** yalnızca akım, yalnızca gerilim, sıfır bileşensiz. Modelin neye
   dayandığını gösterir; Hasan'ın gözlemi (invertörlü şebekede negatif bileşen akımı invertör kontrolüne
   bağlı, güvenilmez) burada işe yarar.
7. **Ölçüm bozulmasına dayanıklılık (FAU):** gürültü seviyesi, CT doyması; sistematik tarama. FAU'nun
   bulgusu "temiz veride en iyi model bozuk veride en iyi olmayabilir"i kendi modellerimizde test eder.

**Uzun vadeli (asıl eksik):**
8. **Röle ucunda gerçek invertör (Hasan'ın en güçlü yanı):** veri gerekiyor; plan CigreMV 20 kV, sonra
   Taylor'ın modeli ya da IRTSD.
9. **Fiziksel açıklama (Hasan'dan yazım dersi):** onlar "neden 10 Ω'da kestik"i fizikle açıklıyor. Biz de
   "yüksek dirençli arızayı neden yakalayabiliyoruz"u açıklamalıyız (büyük ihtimalle güçlü generatör
   kaynağı); sonucun nerede geçerli olup nerede olmadığını dürüstçe gösterir.

**Önerilen sıra (eğitim bittikten sonra):** öğrenme eğrisi → madde 1 ve 2 → madde 4.

*Kaynak: Hasan ve ark. 2026 (§3.2, §4, §7); Oelhaf ve ark. 2026 (arXiv:2608.20181); bu dosyanın 12–14. soruları.*

---

## 16. Şu anki eğitimde veri setinde hangi tür veriler var, nasıl bölünmüş?

### Olay türleri (toplam 9.739 simülasyon)

| Tür | Adet | Açıklama |
|---|---|---|
| **Kısa devreler** | 3.078 | Şebekenin her yerinde; faz-toprak, faz-faz, faz-faz-toprak, üç faz |
| **Anahtarlama olayları** | 5.474 | Arıza değil: yük, kondansatör, hat açma/kapama, trafo enerjilendirme vb. 9 tür |
| **Başlangıç (incipient) arızalar** | 1.187 | Çok kısa süren, kendiliğinden sönen arızalar |

### Bir röle açısından sınıflar

| Sınıf | A | B | Röle ne yapmalı | Eğitimde mi? |
|---|---|---|---|---|
| **Hat içi arıza** (kendi hattının ilk %85'i) | 168 | 207 | **Açmalı** | Evet |
| **Koruma bandı** (kendi hattının %85–100'ü) | 22 | 26 | İkisi de kabul | Hayır (ayrı raporlanır) |
| **Hat dışı arızalar**, toplam | 2.888 | 2.845 | **Açmamalı** | Evet |
| ↳ karşı barada | 184 | 207 | | |
| ↳ sonraki hatlarda | 645 | 223 | | |
| ↳ paralel hatta | 214 | 0 | | |
| ↳ rölenin kendi barasında (ters yön) | 188 | 184 | | |
| ↳ rölenin arkasındaki hatlarda (ters yön) | 199 | 816 | | |
| ↳ şebekenin başka yerlerinde | 1.458 | 1.415 | | |
| **Anahtarlama olayları** | 5.474 | 5.474 | Açmamalı | **Hayır**, yalnızca test |
| **Başlangıç arızaları** | 1.187 | 1.187 | Raporlanır | **Hayır**, yalnızca test |

**Dengesizlik:** açması gereken örnek çok az (A'da 168'e karşı 2.888, ~1'e 17); kayıptaki ~14–17 katlık
ağırlık bu yüzden.

**Hat içi arızaların arıza direncine göre dağılımı:**

| Arıza direnci | ≤ 1 Ω | 1–10 Ω | 10–40 Ω | > 40 Ω |
|---|---|---|---|---|
| A | 3 | 25 | 114 | 26 |
| B | 5 | 46 | 119 | 37 |

Çoğu yüksek dirençli: klasik rölenin zorlandığı, CNN'in fark yarattığı yer. Topraklama her röle için
yaklaşık üçte bir solid, dirençli, rezonans.

### Bölme

**Yük seviyesine göre:** 9.739 simülasyon toplam yüke göre sıralanıp 20 eşit gruba (~487) ayrılır. Bir grup
ya tamamen eğitimde ya tamamen testte.

| | **grouped** | **loqo** |
|---|---|---|
| Test | Her seferinde ~4 yük grubu (%20) | Bir yük çeyreği = 5 komşu grup (%25) |
| Eğitim | Kalan %80 | Kalan %75 |
| Tekrar | 5 parça × 2 tekrar = 10 fold | 4 fold |
| Zorluk | Daha kolay (komşu yükler eğitimde olabilir) | Daha zor (o yük aralığı hiç görülmemiş) |

Örnek (A, grouped, bir fold): eğitimde ~134 hat içi ve ~2.310 hat dışı arıza; testte ~34 hat içi ve ~578
hat dışı.

**Eğitimin içinde ikinci bölme (eşik için):** eğitim verisi yine yük grubuna göre 5'e bölünür, 5 ağ
eğitilir. Eşik, ağların görmediği parçadaki skorlardan "hiçbir hat dışı arızada açma" noktasına kurulur;
test verisini bu 5 ağın ortalaması skorlar.

**Anahtarlama ve başlangıç arızaları eğitimde hiç yok:** her fold modeli onları skorlar; fold modellerinin
yarısından fazlası "aç" derse yanlış açma sayılır.

*Kaynak: `results/ADAPTGRID_FACTS.md` (sınıf tabloları, R_f ve topraklama dağılımı),
`src/review/common.py` (`load_relay_adapt`: sınıf tanımları, 20 yük grubu),
`src/review/zone_cv.py` (`zone_task`, `splits`), `src/review/adaptgrid_run.py` (`cnn_foldmean`).*

---

## 17. Veri bu kadar dengesiz olunca kötü bir öğrenme olmaz mı?

**Dikkat edilmesi gereken bir şey, ama bizde kötü öğrenmeye yol açmıyor; önlemi alınmış.** Asıl yan etkisi
ölçümün hassasiyetinde.

**Dengesizlik ne zaman kötü öğrenmeye yol açar:** 1'e 17 oranında hiç "aç" demeyen bir model bile %94 doğru
görünür; model hep çoğunluk sınıfını söylemeyi öğrenebilir, "doğruluk" bunu gizler.

**Bizde neden olmuyor, dört önlem:**
1. **Kayıp ağırlıklı:** CNN'de bir hat içi arızayı kaçırmak ~14–17 kat pahalı (`pos_weight`); LR'de
   `class_weight="balanced"`; gradient boosting'de azınlık sınıfı çoğaltılıyor (`real_ml.fit_balanced`).
2. **"Doğruluk" kullanılmıyor:** bağımlılık (hat içi) ve yanlış açma sayısı (hat dışı) **ayrı ayrı**
   ölçülüyor; hep "açma" diyen model %0 bağımlılık alır, gizlenemez (Hasan'ın "%97.2 doğruluk"undan bu
   yüzden daha sağlam).
3. **Eşiği biz koyuyoruz:** sınıf oranına göre değil, "hiçbir hat dışı arızada açma" kuralına göre.
4. **Dengesizlik gerçeği yansıtıyor:** gerçek röle de kendi hattındaki arızadan çok daha fazla dış olay
   görür; güvenliği ağır basan bir test doğru bir test.

**Asıl yan etki: az örnek, hassas olmayan ölçüm:**
1. **Bağımlılık tahmini belirsiz:** A'da 168 hat içi arıza, grouped'ın bir fold'unda testte ~34; her
   kaçırılan arıza ~3 puan. B'de sonucun bölme kuralına göre 45–84 % arasında oynamasının bir nedeni.
2. **Alt gruplarda iddia kurulamaz:** 1 Ω altında A'da 3, B'de 5 hat içi arıza.
3. **Öğrenilecek çeşitlilik sınırlı:** 134 eğitim örneği az; bu yüzden çok küçük bir ağ (~5.500
   parametre) kullanılıyor, büyük model ezberlerdi.

**Ne yapılabilir:**
- **Hat dışı örnekleri azaltmak (undersampling): yapılmamalı**, güvenlik kanıtını azaltır.
- **Yapay örnek üretmek (augmentation): riskli**, fiziksel olarak tutarsız dalga şekli üretebilir.
- **Daha fazla gerçek hat içi arıza: doğru yol.** Daha büyük veri (CigreMV'de daha çok hat ve röle) ya da
  aynı şebekenin başka hatlarını röle olarak eklemek (önbellekte 3 hat ucu daha var).
- **Güven aralığıyla raporlamak:** yapılıyor (bağımlılık için gruplanmış bootstrap, yanlış açma için binom
  üst sınırı).

**Kısacası:** dengesizlik öğrenmeyi bozmuyor; az sayıdaki hat içi arıza sonuçları gürültülü yapıyor. Bu
daha fazla veriyle çözülecek bir sorun.

*Kaynak: `src/review/q3_inputs.py` (`cnn_scores`, `pos_weight`), `src/real_ml.py` (`models`,
`fit_balanced`), `src/review/adaptgrid_run.py` (`rates_plus`: bootstrap ve binom sınırları),
`results/ADAPTGRID_FACTS.md`, `results/ADAPTGRID.md` §4.*

---

## 18. Deney istediğimiz sonuçları verdi mi? Başarılı mı, başarısız mı?

**[Tarihsel cevap, 27 Eyl 2026; güncel durum için Soru 42, docs/STEP3.md (adım 3 tamamlandı, REVIEW.md §7 satır 51–55) ve docs/I2_DIRECTION.md (satır 56–59).]**

**Kısa cevap:** bugünkü deney başarılı; projenin genel hedefine göre ise kısmen başarılı. Sağlam bir temel
var, ama asıl soru henüz cevaplanmadı.

### Bugünkü deney (27 Eylül 2026: deterministik yeniden koşu ve ters yön testi)

| Soru | Sonuç | Değerlendirme |
|---|---|---|
| CNN sonuçları tekrarlanabilir mi? | Evet, aynı seed bit düzeyinde aynı sonuç | ✅ Başarılı |
| A rölesindeki sonuç sağlam mı? | 94.6–99.4 %, en fazla 3 yanlış açma (önceden 22'ye kadar) | ✅ Başarılı, iyileşti |
| CNN ters yön arızalarını "anlıyor" mu? | Hiç görmediği 1.387 arızanın hiçbirinde açmadı | ✅ Başarılı |
| Overfitting var mı? | Yok | ✅ Başarılı |
| B rölesinde güvenilir sonuç var mı? | Hayır, sıfır yanlış açmada 45–77 % arası dağınık | ❌ Başarısız, ama nedeni bulundu |
| CNN başka röleye taşınabiliyor mu? | Hayır | ❌ Başarısız (beklenen) |

Deneyin asıl amacına ulaşıldı: sayılar dürüst ve tekrarlanabilir. B'deki başarısızlık da bir bulgu: nedeni
bölme kuralı değil, kararsız eğitim ile tek bir en yüksek skora bağlı eşik.

### Projenin genel hedefleri

| Hedef | Durum | Değerlendirme |
|---|---|---|
| Taylor'ın yöntemini doğru kurmak (CVXPY tasarım aracı) | İki baralı modelde doğru, "imkânsız" sonucu kanıtlı; 14 baralı örnek tekrarlanmadı | 🟡 Kısmen |
| Standart invertörlerde yöntem işe yarıyor mu | IEEE 2800'e uyan invertör sinyali 3–17 kat yutuyor | 🟡 Önemli bulgu, yöntem için kötü haber |
| ML ile klasik röle karşılaştırması (gerçek EMT verisi) | CNN, klasik rölenin göremediği yüksek dirençli arızaları sıfır yanlış açmayla yakalıyor; A'da net, B'de kararsız | 🟡 Kısmen, bir rölede net başarı |
| Değerlendirme protokolü | Kuruldu; eski sonuçlardaki birçok hatayı yakaladı | ✅ Başarılı |
| **Asıl soru: yardımcı sinyal invertör ağırlıklı şebekede korumayı iyileştiriyor mu?** | Uygun veri olmadığı için test edilmedi | ⬜ Henüz cevap yok |

### Genel hüküm

- **Başarısız değil:** yayımlanabilir, dürüst ve tekrarlanabilir sonuçlar var (değerlendirme protokolü,
  klasik rölelerle karşılaştırma, doğru kurulmuş tasarım aracı, A rölesindeki niş, ters yön sonucu).
- **"Başardık" demek için erken:** başlıktaki soru cevapsız; iki bulgu yöntemin aleyhine (standart
  invertörler sinyali yutuyor; doğru hata modeliyle basit durumda sinyale gerek kalmıyor).
- **En dürüst ifade:** "Temel sağlam, bazı yanlış iddialar erken yakalandı, bir rölede güçlü bir sonuç var.
  Asıl soruya geçmek için doğru veri gerekiyor" (CigreMV 20 kV, Taylor'ın 14 baralı modeli).

*Kaynak: `results/ADAPTGRID.md` §4–5, `results/DESIGN.md` §4.1.1 ve §4.4, `REVIEW.md` §1 ve §10, bu
dosyanın 6. ve 15–17. soruları.*

---

## 19. Kıdemli bir ML mühendisi ve bir güç/koruma mühendisi (Hasan'ın yöntemini denerken) nelere dikkat eder?

### ML mühendisi

| Konu | Neden önemli | Bizde durum |
|---|---|---|
| Sızıntı | Test bilgisi eğitime karışırsa sonuç şişer | Yük grubuna göre bölme var. Yeni risk: "arıza yok" sınıfı için arıza öncesi pencereler aynı simülasyondan; aynı simülasyonun pencereleri **aynı fold'da** kalmalı |
| Ön işleme yalnızca eğitimde | Ölçekleyici, polinom, öznitelik seçimi | **En önemli yeni risk:** "en iyi 100 öznitelik" seçimi teste bakılarak yapılırsa sızıntı olur; her fold'da yalnızca eğitim verisiyle |
| Hiperparametre seçimi | Teste bakarak seçilen ayar iyimserdir | C iç fold'larda seçilecek |
| Adil karşılaştırma | Bir modele ayar yapıp diğerine yapmamak haksızlık | CNN hiç ayarlanmadı; SVM'in **varsayılan ve ayarlı** iki sürümü raporlanacak |
| Aşamalı sistemde hata yayılması | Tip yanlışsa yanlış zone modeli çalışır | Testte **tahmin edilen** tip; uçtan uca ölçüm |
| Eşik ve skor | SVM olasılık değil mesafe verir | Sıfır yanlış açma eşiği fold dışı skorlardan |
| Tekrarlanabilirlik | Aynı kod aynı sonuç | `random_state` sabit; yakınsama uyarıları kontrol |
| Önceden kayıt | Sonucu görüp ayar değiştirmek kendini kandırmak | Protokol koşmadan önce commit edilecek |
| Belirsizlik | Tek sayı yanıltır | Güven aralığı, seed yayılımı |
| Birim testleri | Sessiz hatalar | Açı referansı, pencere ortalaması, fold içi seçim için testler |

### Güç / koruma mühendisi

| Konu | Neden önemli | Bizde durum |
|---|---|---|
| Fazör doğruluğu | DC ofset, pencere, ilk çevrimdeki geçici rejim | Akımlarda mimic filtresi, testlerle doğrulanmış |
| Açı referansı | Mutlak açı anlamsız; röleler polarizasyon (bellek) kullanır | Arıza öncesi V₁'e göre referans |
| Birimler | kV/kA ile per-unit karışırsa model yükü öğrenir | Hasan mutlak büyüklük kullanıyor; yük 2.8 kat değiştiği için **per-unit sürümü** de denenecek |
| Karar süresi | Zone 1 hızlı olmalı (iletimde tipik hedef 1–1.5 çevrim) | Hasan'ın 2–2.5 çevrimi zone 1 için yavaş; iki sürede ölçülecek, raporda yazılacak |
| Güvenlik sınıfları | Ters yön, sonraki hat, anahtarlama, inrush, CVT | Hepsi ayrı sayılıyor |
| Sınır davranışı | %85 sınırında fazla erişim riski | %85–100 koruma bandı ayrı raporlanıyor |
| Arıza direnci, topraklama | Yüksek direnç en zor durum | Banda ve topraklamaya göre raporlanıyor |
| Ölçüm trafoları | CT/VT hataları, front-end | Röle front-end'i ve cihaz uyumsuzluğu zinciri; SVM de bunlarla test edilecek |
| Yön elemanı | Ağ şebekede yön belirsizleşir (A rölesi bulgusu) | Yön denetimli ve denetimsiz iki satır |
| Kısayol kontrolü | Model arızayı değil işletme noktasını öğrenebilir | SVM için de arıza öncesi pencere testi (H25) |
| Ayarlanabilirlik | İşletme bunu nasıl ayarlar ve doğrular | Doğrusal SVM'in artısı: katsayılar okunabilir |

### Plana eklenenler
1. Öznitelik seçimi ve ölçekleyici her fold'da yalnızca eğitim verisiyle.
2. Arıza öncesi pencereler kendi simülasyonuyla aynı fold'da.
3. Tahmin edilen tiple uçtan uca değerlendirme.
4. SVM'in varsayılan ve ayarlı sürümleri.
5. Büyüklükler için mutlak (Hasan) ve per-unit (uyarlama) sürümleri.
6. Protokolün koşmadan önce commit edilmesi.
7. SVM için kısayol testi, cihaz uyumsuzluğu testi, yön denetimli/denetimsiz satırlar.
8. 2.5 çevrimin zone 1 için yavaş olduğunun raporda açıkça yazılması.

*Kaynak: Hasan ve ark. 2026 (§4.2, §5); `results/ADAPTGRID.md` §3; `REVIEW.md` (H18, H21, H22, H25).*

---

## 20. CIGRE MV deneyinin sonucu bizim için ne kadar önemli?

**Kısa cevap:** Önemli. TestGrid raporunun "bu veri neyi test edemez" bölümünde (`results/ADAPTGRID.md` §5) eksik diye yazdığımız iki şeyi, yani invertör ağırlıklı rejimi ve ikinci bir şebekeyi, ilk kez test eden deney bu. Projenin asıl sorusunu (enjekte edilen sinyal) ise yine cevaplamıyor.

### Neden önemli
1. **İnvertör ağırlıklı rejime ilk kez giriyoruz.**
   - TestGrid'de invertörler kısa devre gücünün yalnızca %0.14'ü.
   - CIGRE MV'de arızadan 20 ms sonra akım artışının medyan %52'si invertörlerden geliyor (`results/CIGREMV_FACTS.md`).
   - Klasik mesafe koruması tam burada zorlanıyor: invertör akımı 1.2 pu ile sınırlı ve negatif sıra davranışı farklı. Ayar çalışmasında R3 için güvenli bir pozitif erişim bulunamadı.
2. **İkinci bir şebeke, yani genelleme testi.**
   - TestGrid bulgusu 1 şebeke ve 2 röleye dayanıyor (B rölesi kararsızdı).
   - CIGRE MV 20 kV, kablolu, 0.24–4.9 km'lik kısa hatlardan oluşuyor ve 4 yeni röle ekliyor.
   - Jürinin ilk sorusu muhtemelen "başka bir şebekede, invertörlü bir şebekede de böyle mi?" olacak.
3. **Yayınlanmış yöntemle karşılaştırmanın tekrarı.** Hasan'ın SVM'i TestGrid'de sıfır yanlış açma eşiğinde %9–58'e düşmüştü. CIGRE'de bunun tekrarlanıp tekrarlanmadığı test ediliyor.

### Sonucun her hali işe yarar
| Sonuç | Anlamı |
|---|---|
| CNN burada da yüksek kapsama, sıfır yanlış açma | Ana bulgu genelleşiyor |
| CNN burada düşük kalır | TestGrid sonucu şebekeye özgü; "invertörlü ortamda öğrenme de zorlanıyor" dürüst bir sınırlama olur |
| Karışık | Invertör baralarındaki R1/R3 ile diğerlerinin farkı, invertörün etkisini doğrudan gösterir |

### Neyi cevaplamıyor
- Enjekte edilen yardımcı sinyal yok; projenin merkez sorusu bu veride de test edilemiyor.
- Yalnızca şebeke-takipli (grid-following) invertörler var.
- CT/CVT modeli yok, frekans 50 Hz, kanal gecikmesi yok.
- Klasik koruma ayarları kendi çalışma modelimizden geliyor. Bu model R1/R3'te EMT'den |Z1L|'nin 0.24–0.69 katı kadar sapıyor (`results/cigremv/study_validation_ibr.json`), bu yüzden klasik koruma satırı bir belirsizlik taşıyor.
- Hâlâ simülasyon ve aynı üretici ailesi (EvEMTBench); gerçek saha verisi değil.

**Önem sıralaması:** TestGrid ana sonucu > CIGRE MV deneyi > karar süresi / zaman taraması. CIGRE deneyi, ana bulgunun inanılırlığını belirleyen ve raporun sınırlar listesini kısaltan deney.

*Kaynak: `results/ADAPTGRID.md` §4–5; `results/CIGREMV_FACTS.md`; `src/review/ladder_mv.py`; `results/cigremv/study_validation_ibr.json`.*

---

## 21. CIGRE deneyinin cevaplamadığı sınırları nasıl kapatırız?

Beş sınır üç türde. Bir kısmı mevcut veriyle kapanır, bir kısmı yeni veri ya da kendi simülasyonumuzu gerektirir, biri de tamamen kapanmaz ve raporda açıkça yazılır.

### 1. Mevcut veriyle (CIGRE koşusundan sonra, ~1 gün)
| Sınır | Nasıl kapanır |
|---|---|
| Klasik ayarlar kendi çalışma modelimizden geliyor (R1/R3'te 0.24–0.69 pu hata) | **T2 basamağı** çalışma modelinden bağımsız: verinin kendisi üzerinde, fiziksel olarak ayarlanabilir sınır içinde ayarlanan en iyi dörtgen, yani "klasik koruma en iyi ihtimalle bu kadar" sınırı. Ek olarak x_set/R_set ±%20 duyarlılık testi yapılır. Karşılaştırma en temiz R2/R4'te (0.04/0.07 pu). |
| CT modeli yok | `common.ct_saturation` ile 400/1 CT'li ikinci bir koşu. Model simülasyonun içinde değil, sonradan uygulanıyor; raporda böyle yazılır. |
| CVT modeli yok | 20 kV'ta geçersiz: orta gerilimde endüktif VT kullanılır, CVT'nin geçici rejim sorunu yüksek gerilime özgü. TestGrid (110 kV) için `cvt_filter` zaten var. |
| Kanal gecikmesi yok | Sonradan uygulanır: uzak ucun kararı 5/10/20 ms geciktirilir, "kanal koptu" durumu eklenir. İki uçlu satır iyimser üst sınır olmaktan çıkar. |

### 2. Yeni veriyle
- **50 Hz → 60 Hz:** EvEMTBench IEEE 39-bus 345 kV şebekesi, setteki tek 60 Hz sistem (`docs/PLAN.md` WP2). Aynı boru hattı değişmeden çalışır. 60 Hz'de bir çevrim 16.7 ms, 50 Hz'de 20 ms. İş ~1–2 gün, çoğu bilgisayar süresi.

### 3. Kendi EMT simülasyonumuzla (projenin asıl işi)
- **Enjekte edilen sinyal** ve **şebeke-kurucu (GFM) invertör** aynı yoldan çözülür; hiçbir açık veri setinde yoklar.
  - Yol A: Taylor'ın 2026 reachability makalesindeki Simulink IEEE 14-bus modeli (akım sınırlayıcılı 5 GFM invertör; Baeckeland ve ark.). PLAN'da hocaya sorulacak 1 numaralı soru.
  - Yol B: Modeli kendimiz kurmak (Simulink/Simscape ya da PSCAD); önce iki baralı örneği EMT'ye taşımak. Birkaç haftalık iş.
  - Her iki yolda da çıktı EvEMTBench etiket şemasıyla uyumlu üretilirse mevcut boru hattının tamamı (ön uç, ayar merdiveni, CNN, Hasan, protokol) değişmeden kullanılır.
- Şimdiye kadarki iş, enjeksiyonsuz durumun sağlam ölçümü. Proje sorusu bu adım olmadan cevaplanmaz.

### 4. Tamamen kapanmayan
- **Simülasyon ve aynı üretici ailesi.**
  - Kısmen azaltılabilir: PROTECT-90 (farklı ekip, farklı üretici), ya da Taylor'ın laboratuvarı üzerinden HIL testi veya gerçek röle kayıtları (COMTRADE).
  - Gerisi lisans projesi için normal bir sınır ve raporda açıkça yazılır. Gürbüzlük testleri (gürültü, ölçü trafosu hatası, cihaz uyumsuzluğu, CT) bu sınırı daraltır.

### Önerilen sıra
1. CIGRE raporu.
2. Hızlı kazanımlar: ayar duyarlılığı, CT'li koşu, kanal gecikmesi.
3. 39-bus 60 Hz.
4. Enjeksiyon + GFM (Taylor'ın modeline bağlı).

*Kaynak: `docs/PLAN.md` (WP2, danışmana sorular, riskler); `results/ADAPTGRID.md` §4–5; `src/review/common.py` (`ct_saturation`, `cvt_filter`); `src/review/ladder.py` (T2).*

---

## 22. CIGRE sonucunun esas fikrimize (yardımcı sinyal enjeksiyonu) katkısı ne? Şimdi ne bekliyoruz, girdi-çıktı ne?

**Kısa cevap:** Deney, esas fikrin çözmeye çalıştığı sorunun EMT verisinde gerçek olduğunu gösteriyor. Enjeksiyonun kendisini test etmiyor; enjeksiyonun aşması gereken çıtayı ve nerede test edilmesi gerektiğini ölçüyor.

### Esas fikir: girdi ve çıktı
- **Girdi:** şebeke modeli ve belirsizlik kümeleri (arıza yeri, R_f, uzak uç akımı, gürültü).
- **Ara adım:** arızanın ölçümde üretebileceği bölge hesaplanır; iç ve dış arıza bölgeleri çakışıyorsa arızalar "belirsiz"dir.
- **Çıktı:** invertörün basacağı en küçük negatif sıra sinyali δ (CVXPY) ve ayrışma garantisi.

### Katkılar
1. **Teorinin öngördüğü belirsizlik EMT'de ölçüldü.**

   | | Oyuncak model | EMT verisi |
   |---|---|---|
   | Güçlü kaynak | `easy`: 0/30 belirsiz, δ = 0 | TestGrid: sınır her R_f diliminde ayrılıyor (AUC 1.000) |
   | Zayıf kaynak / invertör | 5–10/30 belirsiz, δ 0.4–1.3 pu | CIGRE MV: sınır ayrılmıyor (AUC 0.37–0.90), verideki her R_f diliminde (1 Ω altı arıza neredeyse yok, sıfır dirençli arıza test edilemedi) |

   Bu kesin bir ispat değil, güçlü bir işaret: belirsizlik bizim detektörlerimizle ölçüldü, ama beş farklı yöntem aynı yerde başarısız.
2. **Çıta belirlendi:** pasif tek uçlu en iyi sonuç ≤%16, iki uçlu %75–82 (sıfır yanlış açmada; R1/R3 düzeltilmiş etiketlerle). Enjeksiyonun iddiası: kanal kullanmadan, tek uçtan iki uçlu seviyeye yaklaşmak.
3. **Test yeri belirlendi:** invertör barasındaki kısa kablo röleleri (R1/R3) ve sınırdaki arızalar (uzak bara, sonraki hattın ilk %20'si).
4. **Taylor modelinde olmayan üç şey bulundu:**
   - akım sınırlayıcının doğrusal olmaması (çalışma modelinde |Z1L|'nin 0.24–0.69 katı kadar hata);
   - invertörün devreden çıkmasının "ileri yönlü" bir arıza gibi görünmesi;
   - gerçekçi invertör parametreleri (`ibr_study`: k1 1.9–2.6, y2 ≈ 2.4∠−72°, Imax 1.2 pu).

### Beklentiler (enjeksiyonlu simülasyonla test edilecek)
- **H1:** δ ile sınırdaki ayrışma AUC 1'e yaklaşır ve sıfır yanlış açmadaki kapsama ≤%16'dan yukarı çıkar.
- **H2 (en büyük risk):** Arıza sırasında invertör zaten 1.2 pu sınırında; δ = 0.4–1.3 pu için yer kalmayabilir. Arızaların ne kadarında invertörün sınırda olduğu CIGRE verisinde şimdi ölçülebilir.
- **H3:** Gürültü artışının belirsizliği büyütmesi gerçekçi röle ön ucuyla doğrulanacak.

### Aşamaların girdi-çıktısı
| Aşama | Girdi | Çıktı | Durum |
|---|---|---|---|
| WP1 Tasarım | Dizi ağı, invertör modeli, belirsizlik kümeleri | δ ve garanti, ya da "mümkün değil" | Oyuncak model var |
| WP2 Simülasyon | δ | Enjeksiyonlu EMT dalga şekilleri | Taylor'ın modeli ya da kendi modelimiz |
| WP3 Tespit | 20 ms'lik 3 faz V ve I | Açma kararı ve metrikler | Hazır (bugünkü boru hattı) |
| WP4 Gömülü | Detektör | Karar süresi | CNN gecikmesi ölçüldü |

### Önerilen köprü adımı
Taylor'ın tasarım aracını CIGRE'nin gerçek dizi ağına (`setting_study` / `ibr_study`) uygulamak, belirsizlik kümelerini veriden almak (R_f 0–50 Ω, yük ×2.3, röle gürültüsü) ve şunları cevaplamak:
1. δ = 0 iken statik model belirsizlik öngörüyor mu? EMT'deki ölçümle karşılaştırılır; teorinin EMT'ye karşı ilk kontrolü.
2. Hangi δ gerekiyor?
3. Bu δ invertörün payına sığıyor mu (H2)?

Bunun için aracı iki baradan çok baraya genişletmek gerekiyor (PLAN WP1'deki 14-bus kilometre taşı).

*Kaynak: `README.md`; `docs/PLAN.md` WP1–WP4; `results/CIGREMV.md`; `results/cigremv/ibr_characterisation.json`; `results/cigremv/diagnostics.json`.*

---

## 23. B rölesi neden genelde kötü sonuç veriyor?

**Kısa cevap:** B genel olarak kötü değil. Kötü olan tek bir sayı: CNN'in sıfır yanlış açmadaki kapsaması oynak (%45–77). Sebep modelin kendisi değil, eşiğin nasıl belirlendiği: eşiği birkaç nadir dış arıza belirliyor.

### B birçok konuda A'dan iyi
| | A | B |
|---|---|---|
| Klasik zone 1 (R2) | %6 | %13 |
| Hasan, kendi kuralıyla | %82 | %92 |
| 32P/32Q arka arızayı "ileri" görme | 41/188 | 0/1000 |
| CNN, 2.845'te ≤1 yanlış açma | – | %90–98 (6 çekiliş) |
| CNN, sıfır yanlış açma | %94.6–99.4 | %45–77, oynak |

### Mekanizma
1. Sıfır yanlış açmada eşik, eğitimdeki ~2.845 dış arızanın en yüksek puanına konuyor. Bu bir uç değer istatistiği.
2. B'de en yüksek puanlı dış arızalar, uzak baradaki (bus 3) iki neredeyse sıfır dirençli (0.2–1 Ω) arıza: puanları 9.5 ve 6.0, geri kalanların hepsi 1.2'nin altında (`cigremv_diagnostics.py`, `results/cigremv/diagnostics.json`).
3. Bu arızalar bir fold'un eğitim kısmına düşerse eşik yükseliyor. Fold'lar arasında eşik 4.1–17.6 arasında değişti; kapsama düşük eşikte %93–95, en yüksek eşikte %29. Loqo'da dört fold'un hepsine bu arızalardan biri düştü ve sonuç %45 oldu (`splitdiag_adapt_B_relayfe.json`).
4. A'da iç arızaların 168/168'i en yüksek dış arıza puanının üstünde; B'de 156/207. A'da eşik oynasa da kapsama %92–100 kalıyor.

### Neden bu arızalar iç arızaya benziyor
- **Fizik:** Uzak baradaki sıfır dirençli arıza ile %85'teki iç arıza arasındaki fark, hat empedansının yalnızca %15'i (~1.6 Ω). İkisi de büyük akım ve derin gerilim çöküşü üretiyor.
- **Veri:** Bu tür arızalar nadir (R_f medyanı 25 Ω; B'de ≤1 Ω'luk iç arıza yalnızca 5 tane).
- **Not:** CNN'in bu iki arızaya neden yüksek puan verdiği ölçülmüş değil, hipotez. Ölçülen: eşiği bunlar belirliyor ve kapsama eşiği izliyor.
- **Çürütülen hipotez:** "Yük akışı yönü değişiyor" fikri. B'de akış yönü tüm veride yalnızca 1.3° değişiyor.

### Ders
Sıfır yanlış açmalı çalışma noktası, birkaç uç örneğe bağlı gürültülü bir tahmin. B için dürüst rapor, "2.845'te ≤1 yanlış açma" noktasının binom üst sınırıyla (~600'de 1) verilmesi; orada sonuç kararlı (%90–98).

**CIGRE ile bağlantı:** CIGRE'de de eşiği uzak bara ve sonraki hattın başındaki arızalar belirliyor. B'de bu birkaç nadir arıza (küçük, kararsız çakışma); CIGRE'de sınırdaki arızaların tamamı (büyük, kararlı çakışma).

*Kaynak: `results/ADAPTGRID.md` §4 ("Why relay B's answer moves", Q4, "Reverse faults held out"); `results/ADAPTGRID_FACTS.md`; `results/cigremv/diagnostics.json`.*

---

## 24. İki uçlu korumayı (two-ended) bizden başka deneyen var mı?

**Kısa cevap:** Evet. İki uçlu korumayı biz icat etmedik; onlarca yıldır iletim hatlarında standart. Bizim yaptığımız farklı şey, onu tek uçlu yöntemlerle aynı açık veride, aynı sıfır yanlış açma kuralıyla yan yana ölçmek.

### Tek uçlu ve iki uçlu farkı
A–B hattı, iki ucunda birer röle:
- **Tek uçlu:** A'daki röle yalnız kendi gerilim ve akımına bakar ve "arıza hattın %85'inin içinde mi?" sorusunu tek başına cevaplar. CIGRE'de çöken bu.
- **İki uçlu:** A ve B bir kanal (ör. fiber) üzerinden haberleşir. Her röle yalnızca "arıza önümde mi, arkamda mı?" diye bakar; bu mesafe ölçmekten çok daha kolay. İkisi de "önümde" derse arıza aralarındadır ve hat açılır. Arıza B'nin ötesindeyse B "arkamda" der, açma olmaz.

### Başkaları ne yaptı
- **Sahada:** POTT, DCB ve hat diferansiyeli (87L) gibi şemalar iletimde yaygın. Kısa orta gerilim hatları da pratikte çoğunlukla diferansiyel veya haberleşmeli şemalarla korunuyor (`results/CIGREMV.md` §3).
- **İnvertörlü şebekeler:** Literatürde yaygın kanı, iki uçlu şemaların invertörden daha az etkilendiği; tek uçlu mesafe rölesi ve bazı yön elemanları sorun çıkarıyor. Bildiğimiz kadarıyla IEEE 2800 de yön elemanları çalışabilsin diye invertörlerden dengesiz arızada negatif bileşen akımı istiyor (kaynak metinden doğrulanmadı).

### Bizim sonucumuz
CIGRE'de 67N/67Q iki uçta %75–82, hiç yanlış açma yok; POTT eşdeğeri %81–99. Ama iki koşulla: kanal gecikmesi kadar geç açıyor (20 + d ms), ve 67N/67Q'nun sıfırı yeterli boyutta akım trafosu istiyor (hızlı kontroller, `results/cigremv/quick_checks.json`).

### Neden yine de tek uçlu önemli
İki uçlu şema kanal ister: maliyet, birkaç ms gecikme, kanal koparsa çalışmaz. Dağıtım fiderlerinin çoğunda kanal yok ve kanal düştüğünde yedek yine tek uçlu zone 1. Taylor'ın yardımcı sinyali, kanal olmadan tek uçtan bu seviyeye yaklaşmayı hedefliyor.

*Kaynak: `results/CIGREMV.md` §3 ("What still works", "Quick checks"); `results/cigremv/TABLES.md` A; REVIEW.md §7 satır 39–40.*

---

## 25. Pozitif bir sonucumuz var mı?

**Kısa cevap:** Var, ama hepsi güçlü şebekeden ya da iki uçlu şemalardan. İnvertörlü şebekede tek uçlu tarafta pozitif sonuç yok.

| Sonuç | Sayı | Nerede |
|---|---|---|
| Güçlü 110 kV şebekede tek uçlu CNN, sıfır yanlış açma | %94.6–99.4 (röle A, üç tohum, iki bölme), klasik zone 1 %5–13 | `results/ADAPTGRID.md` |
| CIGRE'de iki uçlu 67N/67Q, sıfır yanlış açma | %75–82 (R1'de düzeltilmiş etiketlerle %81.9) | `results/CIGREMV.md` §3 |
| İnvertörde sinyal için yer | 0.4 pu, tek bir tasarım açısında, iç arızaların %77–78'inde 40 ms'de sığıyor | `results/cigremv/ibr_headroom.json` |

**Değişmeyen negatif:** CIGRE'de tek uçlu hiçbir yöntem %15.8'i geçmiyor. R1/R3 etiket düzeltmesinden sonra da bu iki rölede tek uçlu yöntemler en fazla %3.5.

**Dikkat:** Birinci satır "öğrenme işe yarar" demek değil: aynı kuralla gradient boosting %11'e düşüyor ve sonuç TestGrid'e özgü (REVIEW.md §7 satır 26). Üçüncü satır statik bir hesap; invertörün sinyale kendi tepkisi modellenmedi.

*Kaynak: `results/ADAPTGRID.md`; `results/CIGREMV.md`; REVIEW.md §7 satır 26, 37, 41.*

---

## 26. B1 taraması neyi ölçtü ve ne çıktı?

**Kısa cevap:** B1, modelde bir iç arızayı ona en çok benzeyen dış arızadan ayırmak için invertörün ne kadar büyük bir sinyal (δ) basması gerektiğini ölçtü. Cevap: invertörün karşılayabildiği 0,4 pu, ayrılabilen iç arıza oranını sadece 2–4 puan artırıyor; invertörün tam akımı (1,2 pu) bile 8–13 puan. Bu yüzden bu şebekede δ tasarımına geçmiyoruz.

### Nasıl ölçüldü
- **Model:** CIGRE 20 kV şebekesinin statik modeli (`ibr_study`), karakterize edilmiş invertörlerle.
- **Senaryolar:** İç arızalar hattın %70 ve %85'inde; dış arızalar uzak barada ve sonraki hatların ilk %20'sinde. Dört arıza türü, dört R_f aralığı, üç yük seviyesi, iki topraklama, invertörün iki farklı negatif bileşen davranışı.
- **Ölçüt:** Rölenin 16 ölçüm kanalı (arıza sonrası ve öncesi dizi bileşenleri). Ölçüm hatası kanal başına 0,01 pu. İki arıza, bir kanalda 0,02 pu'dan fazla farklıysa ayrılmış sayılıyor.
- **Sinyal:** δ, 0,2–3 pu büyüklük × 12 açıdan oluşan bir ızgarada doğrudan denendi. Model δ'ya göre doğrusal değil, bu yüzden tahmin yerine her noktada tam çözüm yapıldı.

### Ne çıktı (EMT iç arızalarının bulunduğu hücrelere göre ağırlıklı)

| Modelde ayrılabilen iç arıza | R1 | R2 | R3 | R4 |
|---|---|---|---|---|
| Sinyalsiz | %9,2 | %50,2 | %8,4 | %33,0 |
| δ ≤ 0,4 pu | %13,5 | %54,1 | %10,4 | %37,3 |
| δ ≤ 1,2 pu | %21,3 | %60,6 | %16,7 | %46,4 |

- En az 5 EMT arızası olan her hücre ya sinyalsiz ayrılıyor ya da en zor arızası için 1,2 pu'dan fazlası gerekiyor. Durdurma kuralı R1–R3'te aynen, R4'te özünde sağlandı.
- **Neden:** İç arıza (%85) ile uzak bara arızası arasında hattın sadece 0,3–0,6 Ω'u var. Sinyal iki arızanın ölçümünü neredeyse aynı miktarda değiştiriyor.

### Dikkat
Tarama sinyal lehine iyimser: her arızaya kendi en iyi açısı veriliyor, ölçüm hatası sadece cihaz hatası (modelin kendi hatası, B2, eklenmedi) ve model statik. Model R2'de iç arızaların yarısını sinyalsiz bile ayrılabilir sayıyor, oysa EMT'de tek uçlu hiçbir yöntem sıfır yanlış açmada %8,3'ü geçmiyor. Yani gerçek ihtiyaç bu sayılardan büyük, küçük değil.

### Sonraki adım
Bridge planına göre (`review/bridge/LEAD_REVIEW.md` D): CIGRE'de δ tasarımı (M3) yapılmıyor. Olumsuz sonuç mekanizmasıyla raporlanıyor, tasarım 110 kV TestGrid'de çalıştırılıyor. Bu, Taylor'a soracağımız 4. sorunun ("olumsuz sonuç ilginizi çeker mi?") somut dayanağı.

**Güncelleme (4 Eki 2026):** TestGrid'e taşımak araştırmanın sorusunu cevaplamaz. Orada sinyal zaten gerekmiyor, yani tasarım ancak aracın bir kontrolü olur (Q27). Yön sorusunda da pasif bir eleman dengesiz arızaları sinyalsiz çözüyor (Q29). Sinyal için kalan alan üç fazlı arızalar, I2'yi bastıran invertörler ve invertörün devreden çıkması.

*Kaynak: `results/CIGREMV.md` §3 ("How large δ would have to be"); `results/cigremv/b1_delta_screen.json`; REVIEW.md §7 satır 42.*

---

## 27. B1'den sonra tasarımı 110 kV'a taşımak araştırmamızdan sapmaz mı?

**Kısa cevap:** Ana şebeke yaparsak sapar. 110 kV'ta invertör payı kısa devre kapasitesinin %0,14'ü ve sınır zaten sinyalsiz ayrılıyor (CNN %95–99). Orada ne sinyale ihtiyaç var ne de sinyali basacak anlamlı bir invertör. 110 kV ancak bir kontrol olabilir: tasarım aracı, EMT'nin de sinyal gerekmez dediği yerde "gerekmez" diyor mu?

### Araştırmada kalan yol
- **Soruyu değiştirmek, şebekeyi değil.** B1 sadece erişim sorusunu test etti: iç arıza mı, hattın hemen ötesi mi? Bu, sinyalin en zor kullanımı. Taylor'ın Geometry makalesi bile erişimi rölenin karakteristiğine bırakıyor.
- **Yön (ileri / geri):** İnvertör baralarında 32P/32Q iki yönde de yanılıyor. R1'de arkadaki 156 hattın 17 arızasını ileri, 72 iç arızanın 5'ini geri görüyor; R3'te 93'te 9 ve 85'te 12 (`results/cigremv/TABLES.md` H). İleri ve geri arızalar rölenin iki farklı tarafında, elektriksel olarak uzak. Sinyalin fark yaratma şansı erişimdekinden çok daha yüksek. IEEE 2800'ün invertörlerden negatif bileşen akımı istemesinin nedeni de yön elemanları (bildiğimiz kadarıyla; kaynaktan doğrulanmadı). **Güncelleme (Q29):** Pasif bir eleman (Opoku 2025) bu hatayı dengesiz arızalarda sinyalsiz çözüyor. Sinyal ancak üç fazlı arızalarda, I2'yi bastıran invertörlerde ve invertörün devreden çıktığı olaylarda değer katabilir.
- **Arıza türü:** Taylor'ın Geometry makalesindeki asıl kullanım.
- **Taylor'ın 14 baralı modeli:** İnvertörlü bir şebeke. Gelirse erişim sorusunu daha uzun hatlarda deneyebiliriz.

### Olumsuz sonucun yeri
"Kısa MV hatlarda erişim için invertörün basabileceği sinyal yetmiyor" bir araştırma sonucu. Hemen ardından "ama yön için yetiyor mu?" sorusu gelirse sonuç tek başına kalmaz.

*Kaynak: `results/CIGREMV.md` §1, §3; `results/cigremv/TABLES.md` H; `review/bridge/LEAD_REVIEW.md` D; REVIEW.md §7 satır 42.*

---

## 28. Yeni makaleler (okuma listesi K) yön fikrimiz hakkında ne diyor?

**Kısa cevap:** Bulgumuz (invertör barasında 32Q iki yönde yanılıyor) iletim seviyesinde zaten belgelenmiş. "İnvertör negatif bileşen akımı bassın, röleler düzgün çalışsın" fikri de yeni değil; IEEE 2800 bunu zaten istiyor. Bizim savunabileceğimiz katkı daha dar: akım bütçesi içinde kalan ve belirsizlik kümeleri üzerinden ayırma garantisi olan, tasarlanmış bir δ. Bu δ, iki invertörlü bir dağıtım fiderinde, yüksek arıza direncinde, yön ve faz seçimi için birlikte kullanılacak.

### Ne okuduk (20 makale, tamamı; notlar `papers/notes/G1`–`G4`)
- **Mekanizma (G1):** PES-TR81, Haddadi 2021 ve Chowdhury & Fischer Part I aynı sonuca varıyor. İnvertörün negatif bileşen "kaynak empedansı" bir kontrolcü ürünü: I2 küçük ve V2'ye göre açısı endüktif değil. Bu yüzden 67Q/32Q ters arızayı ileri, iç arızayı geri görebiliyor. Akım sınırlayıcı I2'yi kısıyor; TR81'e göre 0,8 pu yükte yaklaşık 0,45 pu kalıyor, bu da bizim 0,4 pu'luk bütçemizle uyumlu.
- **Çözümler (G1, G2):**
  - IEEE 2800 kuralı (I2, V2 ile orantılı ve 90–100° önde): iletimde 32Q'yu düzeltiyor. Davi 2023'te faz-faz arızasında %100, faz-toprakta %90; hatalar yüksek toprak direncinde.
  - Kontrolcüler (Yang/Popov 2023, Azzouz/Hooshyar 2019, Medhat/Azzouz 2022, Banaiemoqadam 2020): invertörü senkron makine gibi gösteriyorlar. Hiçbirinde belirsizliğe karşı garanti yok; hepsi güçlü şebeke ve düşük arıza direnciyle test edilmiş.
  - Röle tarafı (SEL): 32Q'nun devreye girme eşiğini 1,25·IMAX'e çıkarıyor. **Uyarı:** bu ayarla bizim 0,4 pu'luk sinyalimiz röleye hiç görünmez. Sinyal tasarımı ile röle ayarı birlikte düşünülmeli.
- **En yakın rakipler (G3):**
  - Saleh 2021: ileri/geri ayrımı için harmonik deseni optimizasyonla seçiyor; nominal model, ada modu.
  - Yang, Dyśko 2024: sabit 0,3 pu I2'yi 80 ms basıyor; ada modu, tek faz-toprak arızasını ancak ~4–7 Ω'a kadar görüyor.
  - Opoku 2025: pasif bir yön elemanı; enjeksiyonun gerekli olduğunu söylemeden önce bizim veride denemeliyiz.
- **Teori (G4):** Scott 2014, Xu 2023, Nikoukhah 1998 ve Taylor'ın TAC 2025 Teorem 1'i aynı şeyi söylüyor. Gereken sinyal ≥ (2ε − ölçüm farkı) / N; N, iki hipotezin sinyale verdiği tepkinin farkı. Erişimde (iç arıza ile hemen ötesi) N ≈ 0, yani sinyal çok büyük olmalı; B1 bunu gösterdi. Yönde iki hipotez işaret değiştirdiği için N büyük; umut verici. (Güncelleme, Q29: Yönde pasif bir eleman dengesiz arızaları zaten çözüyor; sinyalin işi üç fazlı arızalarla sınırlı.) Kapalı çevrim (Raimondo 2016) garantisini açık çevrimden alıyor; açık çevrim ayıramıyorsa o da kurtarmıyor.

### Sonraki adımlar
1. Opoku'nun pasif yön elemanını EMT verimizde denemek (enjeksiyon gerekli mi?).
2. SEL'in PSV50 blok mantığını invertör devreden çıkma olaylarında denemek.
3. B1'i teorideki formülle yeniden hesaplamak; ızgara yerine doğrudan en küçük sinyal.
4. Yön için B1 taraması: ileri ve geri arıza kümeleri.

*Kaynak: `papers/README.md` K; `papers/notes/G1_mechanism_industry.md`, `G2_control_remedies.md`, `G3_injection_distribution.md`, `G4_theory.md`; REVIEW.md §7 satır 42–43.*

---

## 29. Pasif bir yön elemanı (Opoku 2025) invertör baralarındaki yön hatasını çözüyor mu?

**Kısa cevap:** Dengesiz arızalarda evet, tamamen çözüyor. Üç fazlı arızalarda ve invertörün devreden çıkmasında çözmüyor. Yani yön için sinyal enjeksiyonu ancak bu kalan durumlarda ya da negatif bileşen akımını bastıran invertörlerde gerekli.

### Ne denedik
- Opoku vd. 2025'in elemanı: ΔY2 = ΔI2 / ΔV2, yani arıza öncesine göre negatif bileşen akımı ve gerilimindeki değişimin oranı.
  - Açısı 45° ile 225° arasındaysa "ileri", değilse "geri".
  - Sadece dengesiz arızalarda devreye giriyor (|I2| ≥ 0,1 |I1|).
- Bizim 32P/32Q ile aynı fazörler, aynı arıza kümeleri, 20 ms. 32P/32Q satırları `TABLES.md` H'yi birebir verdi; karşılaştırma tutarlı.

### Sonuç (20 ms)
| | R1: 32P/32Q → ΔY2 | R3: 32P/32Q → ΔY2 |
|---|---|---|
| Dengesiz iç arıza "ileri" | 58/58 → 58/58 | 60/60 → 60/60 |
| Dengesiz arka arıza yanlışlıkla "ileri" (bara + arka hatlar) | 6 + 17 → **0 + 0** | 4 + 3 → **0 + 0** |
| Üç fazlı iç arıza "ileri" | 9/14 → 0/14 | 13/25 → 4/25 |

- 110 kV'taki A rölesinde de 32P/32Q'nun ters yön hatalarını büyük ölçüde siliyor (21 ve 113 → 0 ve 14).
- **Kalan sorunlar:**
  - Üç fazlı arızalar: negatif bileşen olmadığı için eleman kör. (Güncelleme, Q30: Aynı fikrin pozitif bileşen versiyonu bunu da ilk çevrimde çözüyor.)
  - Bara 3'teki invertörün devreden çıkması: R2'de 227/227, R4'te 123/227 olayı "ileri arıza" sanıyor.
  - Transformatör inrush akımı: rölelerde 2. harmonik kilidiyle çözülür, bunu modellemedik.
- **Önemli şart:** Eleman, verideki invertörler negatif bileşende tepki verdiği için çalışıyor. İleri arızalarda |ΔY2| ≈ 9–10 pu; bu, invertörlerin düşük gerilimdeki ~11 pu'luk negatif bileşen davranışıyla uyumlu. I2'yi bastıran bir invertörde (PES-TR81 ve Haddadi'deki "coupled control" durumu) ölçecek bir şey kalmazdı.

### Araştırmaya etkisi
"İnvertör barasında yön için tasarlanmış sinyal gerekir" fikri daraldı (REVIEW.md §7 satır 44). Sinyalin değer katabileceği yerler:
1. Üç fazlı arızalar: röleye negatif bileşen sinyali sağlar.
2. I2'yi bastıran invertörler.
3. İnvertör açma gibi arıza olmayan olayları ayırmak. Bunun için ayrıca bir blok mantığı da gerekebilir; SEL'in PSV50'si bir örnek.

*Kaynak: `results/CIGREMV.md` §3 ("A passive directional element at the inverter buses"); `results/cigremv/opoku_direction.json`; `src/review/opoku_direction.py`; REVIEW.md §7 satır 44.*

---

## 30. Üç fazlı arızada yön için sinyal gerekiyor mu?

**Kısa cevap:** Hayır, iki ayrı kanıtla. Modelde üç fazlı ileri ve geri arızalar sinyal olmadan da birbirinden çok uzak. EMT verisinde de Opoku fikrinin pozitif bileşen versiyonu (ΔY1) üç fazlı arızalarda yönü ilk çevrimde doğru buluyor. Yani bu veride invertör baralarındaki yön sorunu sinyalsiz çözülüyor. Geriye kalan asıl açık sorun, invertörün devreden çıkmasının arıza gibi görünmesi.

### 1. Model taraması (`b1_direction_screen.py`)
- B1'in modeli ve yöntemi aynen kullanıldı; sadece kümeler değişti:
  - İleri: kendi hattında %10, %50 ve %85'te üç fazlı arızalar.
  - Geri: röle barasında ve arkadaki hatlarda üç fazlı arızalar.
- Sonuç: dört rölede, her arıza direnci aralığında, sinyalsiz bile karışan çift yok (ölçüm hatası 0,02 pu'ya çıkarılsa bile).
- Ayrım pozitif bileşen akımından (I1) geliyor. En yakın çiftler bile 0,40–0,53 pu uzakta, yani hata eşiğinin 20 katı.

### 2. EMT verisi (`opoku_direction.py`)
- ΔY1 = ΔI1 / ΔV1, Opoku'yla aynı açı sektörü.
  - Algılama gerilimle yapılıyor (pozitif bileşen geriliminde %5 değişim). Akımla algılama, invertör beslemeli rölede yüksek dirençli arızaları kaçırıyor.
- R1 ve R3'teki bütün üç fazlı iç arızalarda açı doğru sektörde (84°–149°).
- "ΔY2 veya ΔY1 ileri diyorsa ileri" kuralıyla, 20 ms:

| | R1 | R3 | R2 | R4 |
|---|---|---|---|---|
| İç arıza "ileri" | 72/72 | 85/85 | 71/72 | 76/76 |
| Arka arıza yanlış "ileri" (32P/32Q'da) | 0 (23) | 0 (16) | 3 (2) | 0 (0) |

- **Dürüstlük notu:** Bu kuralı R3'ü gördükten sonra seçtim. R3'te üç fazlı arızanın ilk çevrimindeki geçici dengesizlik ΔY2'yi yanlış açıyla devreye sokuyordu. Kuralın bedeli R2'de 2, TestGrid A'da 21 ek ters hata. Daha güvenli kural ("ΔY2 devredeyse o, değilse ΔY1") R3'te 6 üç fazlı arızayı kaçırıyor.
- Bu elemanlar ilk çevrim elemanı. 40 ms'de bozuluyorlar; R2'de üç fazlı ters arızaların 21/23'ünü ileri sanıyor. Karar ilk çevrimde kilitlenmeli, Opoku da öyle yapıyor.

### Araştırmaya etkisi
- Bu veride, invertör baralarında yön için sinyal enjeksiyonu gerekmiyor. Hem dengesiz hem üç fazlı arızalar pasif elemanlarla ilk çevrimde çözülüyor (REVIEW.md §7 satır 44).
- Sinyalin hâlâ değer katabileceği yerler:
  1. **Arızayı olaydan ayırmak:** İnvertörün devreden çıkması R2'de 227/227, R4'te 123/227 "ileri arıza" görünüyor. Bu bir yön sorunu değil, "arıza mı, olay mı" sorunu.
  2. **I2'yi bastıran invertörler:** Bu veride yok, ayrı simülasyon gerekir.
- Bir sonraki mantıklı adım, invertörün devreden çıkması için SEL'in PSV50 blok mantığını ya da benzerini verimizde denemek.

*Kaynak: `results/CIGREMV.md` §3 ("A passive directional element at the inverter buses"); `results/cigremv/opoku_direction.json`; `results/cigremv/b1_direction_3ph.json`; `src/review/b1_direction_screen.py`; REVIEW.md §7 satır 44.*

---

## 31. İnvertörün devreden çıkmasını gerçek arızadan ayırabiliyor muyuz?

**Kısa cevap:** Sadece güvenlik payı olmadan. Ayırt eden tek özellik olaydan sonraki akım; aradaki pencere çok dar. Burada sinyal enjeksiyonu da işe yaramaz, çünkü devreden çıkan invertör o fiderdeki tek kaynak. Pratik çözüm, invertörün durumunu rölelere bildiren bir sinyal, yani yine bir haberleşme kanalı.

### Sorun
- Bara 3'teki invertör devreden çıkınca R2 ve R4'te bütün yön elemanları "ileri arıza" diyor. Bu bir hata değil; olay gerçekten ileri yönde bir değişim:
  - 12 MW'lık besleme kayboluyor, hattın akış yönü dönüyor.
  - R2'de gerilim %9–11 düşüyor, akım değişimi iç arızalarla aynı seviyede.
- R1 ve R3'te kendi baralarındaki invertörün devreden çıkması "geri" görünüyor; orada sorun yok.

### Ne denedik (`inverter_trip_supervision.py`, 20 ms)
Bütün eşikleri olaylara bakmadan, mühendislik kuralıyla belirledim:

| Ek koşul | R2 iç arıza | R2 invertör açma "ileri" | R4 iç arıza | R4 invertör açma "ileri" |
|---|---|---|---|---|
| Yok | 71/72 | 227/227 | 76/76 | 123/227 |
| Akım ≥ yük akımı (paysız) | 69/72 | **0** | 75/76 | **0** |
| Akım ≥ 1,2 × yük akımı (standart pay) | 60/72 | 0 | 58/76 | 0 |
| Sıfır bileşen var | 41/72 | 0 | 36/76 | 0 |
| SEL PSV50 | 57/72 | 156 | 55/76 | 123 |

- "Yük akımı", invertör devre dışıyken ve yük en yüksekteyken röleden geçen akım. Modelden hesaplandı: 0,229 Imax.
- İnvertör açmada olaydan sonraki akım en fazla 0,20 Imax, iç arızalarda en az 0,23 Imax. Paysız eşik bu dar pencereye düşüyor. Normalde konan %20 pay yüksek dirençli arızaları kaybettiriyor.
- Sıfır bileşen kontrolü faz-faz ve üç fazlı arızaları göremiyor. PSV50 bu olay için tasarlanmamış, işe yaramıyor.

### Araştırmaya etkisi
- Bu olay sinyal tasarımıyla çözülemez: devreden çıkan invertör sinyal de basamaz. Sürekli basılan bir "pilot" sinyal, kaybolunca invertörün çıktığını gösterebilirdi. Ama bu bir tür haberleşme olur ve sürekli negatif bileşen basmak güç kalitesi açısından uygun bulunmadı.
- Pratik çözüm: invertör durum sinyaliyle röleyi bloke etmek ya da ayarını değiştirmek. Bu bir kanal ister. Erişim sonucu (B1) da aynı yere çıkmıştı: invertörlü dağıtım fiderinde güvenilir koruma haberleşme istiyor.
- Böylece bu veride sinyal enjeksiyonunun ne erişimde, ne yönde, ne de arıza/olay ayrımında açık bir değeri kalmadı. Açık kalan tek durum I2'yi bastıran invertörler; o da bu veride yok (REVIEW.md §7 satır 42, 44, 45). Modelde test ettik: Soru 32.

*Kaynak: `results/CIGREMV.md` §3 ("Telling a fault from an inverter disconnecting"); `results/cigremv/inverter_trip_supervision.json`; `src/review/inverter_trip_supervision.py`; REVIEW.md §7 satır 45.*

---

## 32. Negatif bileşen akımını bastıran invertörlerde yön bozuluyor mu, bir sinyal düzeltiyor mu?

**Kısa cevap:** Bozuluyor. Küçük bir sinyal de düzeltiyor, ama yalnızca arızadan sonra ölçülen V2'ye göre ayarlanan türü. Önceden tasarlanıp invertörün kendi çerçevesinde sabitlenen bir sinyal düzeltmiyor. Düzelten davranış, IEEE 2800'ün invertörlerden zaten istediği şey: I2'yi V2'nin 90° önünde basmak. Ek olarak küçük V2'de yeterli kazanç gerekiyor; bu standardın açık bıraktığı bir ayar.

### Neden bu test
- Yön sonucumuz (Soru 29–30) bir şeye dayanıyordu: veri setindeki invertörler arızada negatif bileşen akımı basıyor, ΔY2 elemanı da bunu ölçüyor.
- Eski tip ("coupled control") invertörler I2 basmaz, yani I2 = 0. Veride böyle invertör yok. Bu yüzden testi B1'in statik modelinde yaptık: aynı şebeke, yük durumları, topraklama ve arıza dirençleri.
- Taylor'ın sinyali için bu veride kalan tek boşluk buydu (Soru 31'in sonu).

### Ne çıktı (`i2_suppressed_direction.py`, dengesiz arızalar, "ΔY2 devredeyse ΔY2, değilse ΔY1" kuralı)

| İnvertör davranışı | R1 iç arıza "ileri" | R3 iç arıza "ileri" | R4 arkadaki arıza "ileri" (hata) |
|---|---|---|---|
| Kayıttaki gibi (kontrol) | %95,5 | %91,4 | %2,4 |
| I2 bastırılmış | **%74,2** | **%51,9** | **%32,1** |
| Bastırılmış + V1'e göre sabit sinyal (en iyi genlik ve açı) | %90,1 | %68,0 | %9,9 |
| Bastırılmış + V2'nin önünde 0,1 pu (küçük V2'de k = 5) | %99,6 | %99,7 | %0,8 |
| IEEE 2800, k = 6 | %99,7 | %100 | %0 |
| IEEE 2800, k = 2 | %94,2 | %87,4 | %3,2 |

- **Bastırınca yön bozuluyor.**
  - R1 ve R3'te iç arızaların bir kısmı kaçıyor, çünkü ΔY2 devreye giremiyor (R3'te hiç).
  - R4'te arkadaki arızaların üçte biri "ileri" sanılıyor; bu bir güvenlik hatası.
  - R2 etkilenmiyor.
- **V1'e göre sabit sinyal düzeltmiyor.**
  - Her röle için 48 genlik/açı denemesinin en iyisini sonradan seçtik; hiçbiri yetmiyor.
  - Sinyal büyüdükçe kötüleşiyor. R2 ve R4'te 0,1 pu ve üstü, arkadaki arızaların %30–46'sını "ileri" yapıyor.
  - Sebep: arızada V2'nin V1'e göre açısı arıza tipine ve dirence göre değişiyor. V1'e göre sabitlenmiş bir akım, ΔV2'ye karşı her arızada başka bir açıda kalıyor.
- **V2'ye göre ayarlanan sinyal düzeltiyor.**
  - Sinyalin büyüklüğü 0,1 pu yetiyor.
  - Belirleyici olan, V2'nin en küçük olduğu yüksek dirençli arızalardaki kazanç. Kazanç 2'de kalırsa sonuç IEEE k = 2 satırıyla aynı oluyor, yani yarım çözüm.
  - Kazançsız, her V2'de sabit 0,1 pu basan sürüm V2 sıfıra yaklaşınca tanımsız. Model R4'teki arızaların beşte birinde çözülemedi, o yüzden o satırı kullanmadık.

### Araştırmaya etkisi
- **Olumlu taraf:** sinyal fikrinin bu veride işe yaradığı ilk yer burası. Sinyal gerekiyor ve küçük bir sinyal yetiyor.
- **Ama gereken sinyal kapalı çevrim.** Arızadan sonra ölçülen V2'ye göre ayarlanıyor. Bu, IEEE 2800'ün zaten istediği davranış; gereken kazanç (küçük V2'de yaklaşık 5) ise bir ayar. Taylor'ın tasarımının açık çevrim biçimi, yani önceden seçilip invertörün çerçevesinde sabitlenen δ, işe yaramıyor.
- **Pratik çözüm:** bir şebeke kodu gereksinimi ("I2'yi V2'nin önünde, yeterli kazançla bas"), tasarlanmış bir δ değil.
- **Taylor'a sorulacak soru:** Tasarım çerçevesi V2'ye göre ayarlanan, yani geri beslemeli bir sinyal üretebilir mi? Yoksa bu durumda doğru araç şebeke kodu mu?
- **Sınırlar:**
  - Statik model; EMT'de denenmedi. **[19 Eki 2026: EMT'de denendi (PR #57, #58): bastırma yönü yalnızca rölenin arkasındaki invertör bağlantılı yük payı s → 1 olunca bozuyor; IEEE 2800'ün V2'ye referanslı akımı EMT'de (iki kontrol aralığında da) yönü düzeltiyor; tasarlanmış δ küme testi için yönü sertifikalıyor ama klasik elemanı düzeltmiyor ("δ garantiyi satın alır, kararı değil"); REVIEW.md §7 satır 56–59; bkz. docs/I2_DIRECTION.md.]**
  - Sinyal akım sınırlayıcıdan sonra eklendi; 0,1 pu sığıyor.
  - Sadece ilk çevrimdeki fazör elemanları test edildi.

*Kaynak: `results/CIGREMV.md` §3 ("Inverters that suppress negative-sequence current"); `results/cigremv/i2_suppressed_direction.json`; `src/review/i2_suppressed_direction.py`; REVIEW.md §7 satır 46.*

---

## 33. Sinyal hiçbir yerde işe yaramadı; sorun veride mi?

**Kısa cevap:** Veride bir hata yok. Sonucu belirleyen şey, verinin temsil ettiği şebeke türü. Kısa hatlı, 20 kV'luk, şebekeyi izleyen (grid-following) invertörlü bir dağıtım fiderinde Taylor'ın yöntemine iş kalmıyor. Bu, yöntemin başka bir şebekede de çalışmayacağı anlamına gelmiyor.

### Verinin hatası değil
- Bulduğumuz veri sorunlarını düzelttik ya da kontrol ettik:
  - R1/R3'teki konum etiketi hatası (REVIEW.md §7 satır 41);
  - arıza öncesi etiket sızıntısı (satır 25).
- Düzeltmelerden sonra sonuçlar değişmedi.

### Sonucu şebekenin kendisi belirliyor
- **Erişim:** Hatlar çok kısa. Hattın %85'indeki arıza ile uzak baradaki arıza arasında sadece 0,3–0,6 Ω var. Sinyal ikisini de aynı miktarda kaydırıyor. Bunu Taylor'ın kendi Teorem 1'i de öngörüyor; hangi veriyi kullansak, kısa hatlı bir fiderde aynısı olur.
- **Yön:** Bu invertörler arızada zaten I2 basıyor (IEEE 2800'ün istediği gibi). O yüzden yön sinyalsiz çözülüyor.
- **İnvertörün devreden çıkması:** Çıkan invertör sinyal de basamaz. Bu mantıksal bir sonuç, veriye bağlı değil.
- **I2 bastıran invertörler:** Önceden sabitlenmiş sinyalin işe yaramamasının sebebi de genel: V2'nin açısı arıza tipine göre değişiyor.

### İki şebeke, iki uç
- TestGrid (110 kV, güçlü şebeke): sınır sinyalsiz zaten ayrılıyor, δ'ya gerek yok.
- CIGRE MV (20 kV, kısa hatlar, invertörlü): δ gerekiyor ama yetmiyor.
- Yöntemin yeri büyük ihtimalle ikisinin arası: daha uzun hatlar ve zayıf, invertör ağırlıklı kaynaklar. Şebeke kurucu (grid-forming) invertörlü sistemler de aday.

### Verinin gerçek sınırları
- Hiçbir kayıtta enjekte edilmiş sinyal yok. Sinyalli sonuçlarımızın hepsi statik modelden; EMT'de doğrulanmadı. **[19 Eki 2026: artık doğrulandı: adım 3'te δ kendi üç baralı PSCAD şebekemizde EMT'de gerçekten enjekte edildi (17–18 Eki, PR #44, #56); tasarım noktası 225°'de 1,12 pu, ρ = 0,1, invertörün yaklaşık %93'ü; "δ garantiyi satın alır, tespiti değil": gerçekçi gürültüde her dedektör her arızayı δ'sız yakalıyor; REVIEW.md §7 satır 51–55; bkz. docs/STEP3.md, results/FRAMES.md.]**
- Sadece şebekeyi izleyen invertörler var; şebeke kurucu yok.
- Sadece iki şebeke var; uzun hatlı, invertörlü bir şebeke yok.

### Ne yapmalı
- Uzun hatlı ya da şebeke kurucu invertörlü bir şebekede, sinyali gerçekten basan EMT simülasyonları.
- En iyi aday Taylor'ın 14 baralı modeli. Bu yüzden görüşmede hat verisini ya da Simulink modelini istiyoruz.

*Kaynak: `results/CIGREMV.md` §3–§5; `results/ADAPTGRID.md`; REVIEW.md §7 satır 25, 41, 42, 44–46; Soru 26, 31, 32.*

---

## 34. Taylor'ın yönteminin (tasarlanmış sinyal δ) nerede çalışmasını umuyoruz?

**Kısa cevap:** Üç koşulun bir arada olduğu yerde: uzun hat, invertör ağırlıklı (zayıf) kaynak ve haberleşme kanalı olmaması. Sinyalin biçimi de önemli: ölçülen gerilime göre ayarlanan, kapalı çevrim bir sinyal olmalı. Bu henüz bir hipotez; açık veride bu koşulları birlikte taşıyan şebeke yok.

**[19 Eki 2026: adım 3 tamamlandı; δ kendi üç baralı PSCAD şebekemizde EMT'de enjekte edildi (PR #44, #56); REVIEW.md §7 satır 51–55; bkz. docs/STEP3.md. Uzun hat koşulu: statik model, Q2/Q3 bekliyor; ön kontrol uzunluk çarpanını 1–2× ile sınırlıyor ve kayıtlı ölçütte sunumun iddiası bu şebekede 2×'e kadar tespit için tutmuyor (klasik eleman 1, 1,5, 2×'te 48 arızanın 0'ını kaçırıyor); bkz. docs/LONG_LINES.md.]**

### Neden bu üç koşul
Her koşul, yöntemin bizim iki şebekemizde neden işe yaramadığından çıkıyor:

| Koşul | Neden gerekli | Dayanak |
|---|---|---|
| Uzun hat | İç arıza ile hemen ötesindeki arızanın sinyale farklı tepki vermesi için aralarında yeterli hat empedansı olmalı. CIGRE MV'de bu fark sadece 0,3–0,6 Ω. | B1 (Soru 26), Taylor'ın Teorem 1'i |
| İnvertör ağırlıklı kaynak | Güçlü şebekede sınır sinyalsiz zaten ayrılıyor, sinyale gerek kalmıyor. | TestGrid 110 kV (δ = 0'da ayrılıyor) |
| Haberleşme kanalı yok | Kanal varsa iki uçlu şemalar zaten çalışıyor (%75–82). Sinyalin değeri, tek uçlu bir çözüm olması. | CIGRE MV iki uçlu sonuçları |

### Sinyalin biçimi
- I2 bastıran invertör testinde önceden sabitlenen sinyal işe yaramadı. Arızadan sonra ölçülen V2'ye göre ayarlanan sinyal işe yaradı (Soru 32).
- Yani yöntemin şansı, sinyali ölçüme göre ayarlayan, geri beslemeli bir tasarımda.
- IEEE 2800 bu davranışı iletime bağlı invertörlerden istiyor. Dağıtıma bağlı invertörler için bildiğimiz kadarıyla böyle bir zorunluluk yok. Tasarlanmış bir sinyalin anlam kazanabileceği yer orası.

### Somut aday
- Kırsal 34,5–69 kV hatlar: uzun (onlarca km), ucunda büyük bir güneş ya da rüzgâr santrali, fiber kanalı yok.
- Şebeke kurucu (grid-forming) invertörlü sistemler. Taylor'ın 14 baralı modeli bu türden ve yöntem orada geliştirildi.

### Nerede çalışmasını beklemiyoruz
- Kısa kablolu, 20 kV'luk kent içi dağıtım fiderleri (CIGRE MV).
- Güçlü, senkron kaynaklı iletim şebekeleri (TestGrid). Orada zaten bizim öğrenen detektörümüz (CNN) %95–99 yakalıyor.

> **Güncelleme:** Uzun hat hipotezini modelde kaba bir taramayla test ettik; 3 kata kadar desteklenmedi. Bkz. Soru 36.

### Nasıl kontrol ederiz
1. **Modelde, hemen:** B1 taramasını hatları uzatılmış CIGRE MV modelinde tekrar koşmak. Sinyalin erişime katkısı hat boyuyla artıyor mu?
2. **EMT'de:** Taylor'ın 14 baralı modelinde ya da kendi simülasyonumuzda sinyali gerçekten basmak. **[19 Eki 2026: yapıldı, kendi üç baralı PSCAD şebekemizde (PR #44, #56); REVIEW.md §7 satır 51–55; bkz. docs/STEP3.md. Madde 1 için bkz. docs/LONG_LINES.md: statik model, Q2/Q3 bekliyor.]**

*Kaynak: Soru 26, 31–33; `results/CIGREMV.md` §3–§4; `results/ADAPTGRID.md`; REVIEW.md §7 satır 42, 44–46.*

---

## 35. Soru 34'teki koşulları (uzun hat, invertör ağırlıklı kaynak) sağlayan veri setleri hangileri?

**Kısa cevap:** Hazır veri olarak hiçbiri ikisini birden tam sağlamıyor, ve hiçbirinde sinyal basılmamış. "Haberleşme kanalı yok" koşulu verinin değil, bizim değerlendirmemizin özelliği: her veri setinde röleyi tek uçlu çalıştırabiliriz. Sinyali gerçekten test etmek için model gerekiyor; veri seti yetmiyor.

| Kaynak | Uzun hat | İnvertör ağırlıklı | Sinyal eklenebilir mi | Not |
|---|---|---|---|---|
| EvEMTBench multigrid 110 kV | Kısmen: hatlar 1–32 km | Kısmen: kaynakların yarısı invertör olabilir, ama dış şebeke 800–8.000 MVA, invertörler 20–50 MVA | Hayır | Bizim formatımız, kodumuz çalışır; 105 rastgele topoloji; henüz indirilmedi |
| EvEMTBench multigrid 345 kV | Evet: 1–111 km | Hayır: invertör yok | Hayır | Sadece senkron makineler |
| IRTSD (PNNL) | Muhtemelen (230/500 kV); hat uzunluğu sayfada yazmıyor | Kısmen: yaklaşık %40 invertör | Evet: PSCAD modeli açık ve değiştirilebilir | 5.500 olay, 29,6 GB, CC BY 4.0; PSCAD lisansı gerekir; 60 Hz |
| PNNL T&D test sistemi | Belirtilmemiş | GFL + GFM invertör modelleri | Evet (model) | Sadece model ve 3 örnek, olay verisi yok; PSCAD |
| PV santrali hatları (IEEE 9 bara, DataPort) | Belirtilmemiş | PV santrali | Hayır | Sadece akım var, gerilim yok: mesafe rölesi için kullanılamaz; ücretli |
| PROTECT-90 | 90 kV çift hat | Hayır: invertör yok | Hayır | Ölçüm zincirini doğrulamak için |
| Taylor'ın 14 baralı modeli (Baeckeland) | Belirtilmemiş | Evet: şebeke kurucu | Evet | Yazarlardan istenmesi gerekiyor |

### Ne anlama geliyor
- **Pasif yöntemleri uzun hatta denemek için:** EvEMTBench multigrid 110 kV. Uzun hattı ve invertöre yakın olan topolojileri seçebiliriz. Ama invertörler yine GFL ve zaten I2 basıyor; sinyal testi yapılamaz.
- **Sinyali test etmek için:** sinyali basabileceğimiz bir model gerekiyor. Seçenekler:
  1. Kendi statik modelimizde hatları uzatıp B1'i tekrar koşmak. En ucuzu, hemen yapılabilir; ama EMT değil.
  2. Taylor'ın 14 baralı modeli. En uygun, şebeke kurucu; ama istememiz gerekiyor.
  3. IRTSD'nin PSCAD modeli. Açık, iletim seviyesi; ama PSCAD lisansı gerekiyor.

*Kaynak: `papers/notes/D_ml_and_datasets.md` §15–16; Soru 13–14; EvEMTBench makalesi (arXiv:2608.19777, multigrid parametreleri); IEEE DataPort sayfaları: IRTSD (DOI 10.21227/mp6d-j677), PNNL T&D modeli (DOI 10.21227/z3r5-p932), "Transients in transmission lines connected to Photovoltaic Farms".*

---

## 36. Hatları uzatınca sinyal erişime daha çok yardım ediyor mu?

**Kısa cevap:** Modelde 3 kata kadar hayır. Hat uzayınca asıl sinyalsiz (pasif) ölçüm iyileşiyor. İnvertöre sığan 0,4 pu'luk sinyalin katkısı her uzunlukta küçük kalıyor (1–11 puan). Soru 34'teki "uzun hat" hipotezi bu modelde desteklenmedi.

### Ne yaptık (`b1_long_lines.py --coarse`)
- B1 taramasını, korunan hat ve ötesindeki hatlar 2 ve 3 kat uzun olacak şekilde tekrarladık. Başka hiçbir şeyi değiştirmedik.
- 10 kat denedik ama olmadı: 20 kV'luk fider o uzunlukta invertörün gücünü taşıyamıyor ve arıza öncesi yük akışı çözülmüyor. Model bunu sessizce geçiyordu; artık betik kontrol ediyor.
- Izgara kaba. Sinyalsiz ayrılabilirliği olduğundan yüksek, sinyalin katkısını olduğundan düşük gösteriyor. Ama bu sapma her uzunlukta aynı, o yüzden sadece eğilime bakıyoruz.

### Ne çıktı (sinyalsiz ayrılabilen iç arıza oranı · 0,4 pu'nun eklediği · 1,2 pu'nun eklediği)

| Röle | ×1 | ×2 | ×3 |
|---|---|---|---|
| R1 | %19 · +3 · +13 | %34 · +3 · +14 | %55 · +8 · +10 |
| R2 | %54 · +3 · +17 | %76 · +1 · +6 | %81 · +5 · +8 |
| R3 | %20 · +2 · +7 | %30 · +2 · +12 | %32 · +3 · +15 |
| R4 | %47 · +6 · +11 | %59 · +4 · +10 | %64 · +11 · +19 |

- **Pasif ölçüm hızla iyileşiyor:** ×1'den ×3'e 12–35 puan.
- **Sinyalin katkısı aynı hızda büyümüyor:**
  - 0,4 pu sadece R1 ve R4'te, ×3'te biraz artıyor.
  - 1,2 pu'nun katkısı rölelere göre artıyor ya da azalıyor; ortak bir eğilim yok.
- **Anlamı:** hat uzadıkça sınır, sinyal işe yaramaya başlamadan önce pasif olarak ayrılabilir hale geliyor. Bu da önceki tabloyla uyumlu: güçlü ve uzun hatlı şebekede (TestGrid) sinyale gerek yoktu.

### Sınırlar
- Kaba ızgara.
- Sadece 3 kata kadar: hatlar 6–12 Ω, iç arızanın ucu ile uzak bara arası en fazla 1,74 Ω.
- Statik model, EMT değil; 20 kV.
- Gerçekten uzun hatlar (yüksek gerilimde onlarca km) bu modelle test edilemiyor. Onun için Taylor'ın modeli ya da IRTSD gerekiyor (Soru 35).

**[19 Eki 2026: bu hâlâ erişim sonucu (REVIEW.md §7 satır 47); tespit sorusu docs/LONG_LINES.md'de (dal long-lines): ön kontrol uzunluk çarpanını 1–2× ile sınırlıyor (temel şebekenin yük akışı); kayıtlı ölçütte sunumun iddiası bu şebekede 2×'e kadar tespit için tutmuyor (klasik eleman 1, 1,5, 2×'te 48 arızanın 0'ını kaçırıyor); statik model, Q2/Q3 bekliyor.]**

*Kaynak: `results/CIGREMV.md` §3 (B1, "Longer lines"); `results/cigremv/b1_long_lines_coarse.json`; `src/review/b1_long_lines.py`; REVIEW.md §7 satır 47.*

---

## 37. Taylor'a mailde söylediğimiz iddialar doğrulandı mı?

**Kısa cevap:** Eğilimler doğrulandı, kesin sayılar tam doğrulanmadı. Güçlü kaynakta sinyal gerekmiyor, zayıf kaynakta gerekiyor, gürültü artınca çok daha fazlası gerekiyor: bunlar tutuyor. "0,4–0,7 pu" ve "1 pu'yu geçiyor, invertör veremez" ise modellemeye çok bağlı.

| Mailde dediğimiz | Durum | Ayrıntı |
|---|---|---|
| Tasarımı CVXPY ile iki baralı örnekte yeniden kurduk | Yapıldı | `src/aux_signal_toy.py` (CVXPY + Clarabel). Aracın bulduğu sinyaller tam en küçük değil: 0,51 pu yerine kesin minimum 0,50 pu (REVIEW.md §7 satır 1, 5) |
| Güçlü senkron kaynakta sinyal gerekmiyor | Tutuyor | Bu iki baralı modelde kanıtlı (satır 2). 110 kV gerçek EMT verisinde de aynısı çıktı |
| Zayıf kaynak/invertörde yüksek dirençli toprak arızaları ayrılamıyor, ~0,4–0,7 pu gerekiyor | Kısmen | Ayrılamama doğru (30 arızanın 5–7'si). Akım sınırı olmayan modelde 0,50–0,69 pu: mailde dediğimiz. Ama sayı modele bağlı: %10 güvenlik payıyla 0,67–1,36 pu; açı belirsizliği doğru modellenince 0,55–1,05 pu; invertörün faz başına akım sınırı probleme eklenince ~~0,16–0,26 pu~~ (B5) **[geri çekildi, REVIEW.md §7 satır 49: limit problemin içindeyken tasarım 0,52 / 0,32 / 0,40 pu veriyor; 0,16–0,26 asla alıntılanmamalı]**. O küçük sinyalleri her durumda basmak için de invertörün faz başına 1,4–1,8 pu verebilmesi gerekiyor (satır 1, 3) |
| Gürültü %50 artınca iki kat daha çok belirsiz durum, sinyal 1 pu'yu geçiyor, invertörün verebileceğinden fazla | Tutuyor | İki kat doğru (30'da 5 → 10). Akım sınırı olmayan modelde 1,32 pu. Sınır faz başına doğru eklenince (B5) 1,2 pu'da güvenceli bir tasarım yok: en küçük aday 0,72 pu, arıza noktalarının arasında tutmuyor; onu basmak için de faz başına ~1,9 pu gerekir. Ara kontroldeki "0,76 pu ile çözülür" yanlıştı (satır 4) |
| İkimizin ISAIA'da kabul edilmiş makalesi var | Repoda yok | Kontrol edilemedi |

**Not (B5, 5 Oct 2026):** Akım sınırlı sayılar düzgün yeniden koşuldu. Ara kontrol (0,20–0,32 pu ve ~0,76 pu), gerçekte invertörün taşıyamayacağı akımları da kabul eden gevşek bir kural kullanmıştı. Doğru per-faz kuralıyla ~~0,16–0,26 pu~~ **[geri çekildi, REVIEW.md §7 satır 49: limit problemin içindeyken tasarım 0,52 / 0,32 / 0,40 pu veriyor; 0,16–0,26 asla alıntılanmamalı]** ve %50 fazla gürültüde güvenceli tasarım yok (`results/DESIGN.md` §3, §4.1; REVIEW.md §7 satır 3–4).

### Görüşmede sorulursa
> ~~"In the email I quoted 0.4–0.7 pu; that holds without the current limit. With the inverter's per-phase limit inside the problem it drops to about 0.16–0.26 pu, but injecting it on top of the inverter's own current needs 1.4–1.8 pu per phase. With 50 % more noise we find no certified design at a 1.2 pu limit."~~

**Düzeltme (16 Oct 2026):** 0,16–0,26 pu bir işaret hatasından geliyordu (REVIEW.md §7 satır 49). Doğru cümle:
> "In the email I quoted 0.4–0.7 pu; that holds, also with the inverter's per-phase limit inside the problem: 0.32–0.52 pu on the presets, about the unconstrained value. Injecting it on top of the inverter's own current needs 1.6–1.8 pu per phase. With 50 % more noise there is a design only if the inverter can be trusted to 2.1 pu. In a PSCAD test on the two-bus circuit the design held: every fault separated with its margin, and no false alarm, for an inverter that keeps δ and cuts its positive-sequence current." 

*Kaynak: README.md ("What is already here"); REVIEW.md §7 satır 1–6; `results/DESIGN.md` §3, §4.1; `review/WP1_REPORT.md`; `results/CIGREMV.md` §3 ("Room in the inverter").*

---

## 38. Taylor'ın hangi makaleleri NSF'yi ve NREL'i anıyor?

**Kısa cevap:** Taylor'ın 2025–2026 makalelerinin hepsi aynı NSF projesinden fonlanıyor (Grant 2411925). NREL ise Nathan Baeckeland üzerinden geliyor: Baeckeland NREL'de ve şebeke kurucu (GFM) invertör modelini yapan kişi. Yani maildeki iki seçenek, "NSF projenizin simülasyon altyapısı" ve "NREL modelleri", büyük ihtimalle birbirine yakın.

### NSF (Grant 2411925)
| Makale | NSF teşekkürü |
|---|---|
| Active Fault Detection in Static Systems (IEEE TAC, 2025) | Var |
| Geometry of Distance Protection (2025) | Var |
| Distance Characteristics with Incremental Quantities (2026) | Var |
| Reachability-based Time-domain Distance Protection (2026) | Var |
| Auxiliary Signal Based Distance Protection (2023) | Metinde bulunamadı |

### NREL
- **Reachability-based Time-domain Distance Protection (2026):** ortak yazar Nathan Baeckeland. Makalede NREL'in yeni adıyla, "National Laboratory of the Rockies" olarak geçiyor; DOE sözleşme numarası (DE-AC36-08GO28308) NREL'inki.
- **Baeckeland, Yang & Seo (2026, IEEE TPWRS), "Unified Model for Current-Limiting GFM Inverters":** tamamen NREL çalışması. Şebeke kurucu invertör modeli ve 14 baralı Simulink test sistemi buradan.

### Görüşme için
Taylor "Nathan'ın modeli" ya da "Baeckeland'ın modeli" derse, NREL'in şebeke kurucu invertör modelini kastediyor. Onun simülasyonları büyük ihtimalle bu modele dayanıyor.

*Kaynak: makalelerin teşekkür ve yazar satırları (`papers/Taylor_2025_Geometry_of_Distance_Protection.pdf`, `papers/Taylor_2026_*.pdf`, `papers/library/Taylor_2025_Active_Fault_Detection_Static_Systems.pdf`, `papers/library/Baeckeland_2026_Unified_Model_Current_Limiting_GFM_Inverters.pdf`); `papers/notes/A_taylor_line.md` §5.*

---

## 39. Projede invertörün amacı ne?

**Kısa cevap:** İki rolü var. Arıza akımını sınırladığı için mesafe rölesini yanıltıyor, yani sorunun kaynağı. Ama çıkışı yazılımla kontrol edildiği için Taylor'ın tasarlanmış sinyalini (δ) basıp röleye yardım edebiliyor, yani çözümün aracı.

### 1. Şebekedeki normal işi
Güneş paneli, rüzgâr türbini ve batarya DC ya da düzensiz bir akım üretir. İnvertör bunu şebekenin 50/60 Hz AC'sine çeviren güç elektroniği cihazı; yenilenebilir santrallerin şebekeye bağlandığı kapı.

### 2. Neden sorun yaratıyor
- Dönen jeneratörler arızada normal akımlarının 5–10 katını verir; mesafe rölesi arızayı bu büyük akımdan ve gerilim düşümünden anlar.
- İnvertör kendini korumak için akımını en fazla ~1,2 pu'da tutar (normalin %20 fazlası).
- Röle arızayı göremeyebilir ya da yerini yanlış hesaplayabilir. İnvertör arttıkça sorun büyüyor.

### 3. Taylor'ın fikrinde çözümün parçası
İnvertöre arızada küçük, tasarlanmış bir negatif bileşen akımı (δ) bastırılıyor. Bu sinyal arızaları röle için ayırt edilebilir yapıyor.

### 4. Projede invertörle ne yapıyoruz
Gerçek bir invertör kullanmıyoruz, modelliyoruz:
- açık veride (EvEMTBench) invertörlerin arızadaki davranışını inceledik;
- kendi modellerimizde δ basmayı hesapladık;
- önerdiğimiz EMT simülasyonunda invertör modeli δ'yı gerçekten basacak ve röle/detektörlerin bunu yakalayıp yakalamadığını test edeceğiz. **[19 Eki 2026: yapıldı; adım 3'te invertör modeli δ'yı kendi üç baralı PSCAD şebekemizde gerçekten bastı ve dört dedektör sınandı (PR #44, #56): δ garantiyi satın alıyor, tespiti değil; REVIEW.md §7 satır 51–55; bkz. docs/STEP3.md.]**

*Görüşmede:* "The inverter is both the cause and the cure: it limits fault current, which confuses distance relays, but because it is software-controlled it can also inject the designed signal that helps them decide."

*Kaynak: Soru 1, 34; `results/CIGREMV.md` §1 (invertörlerin arıza akımı payı); `papers/notes/A_taylor_line.md`.*

---

## 40. Tasarımı yazılımda tam olarak nasıl yapıyoruz (optimizasyon, CVXPY)?

**Kısa cevap:** Her durumun röle ölçümünü bir "bulut" (zonotop) olarak yazıyoruz. Bulutların örtüşüp örtüşmediğini doğrusal programla (LP) kontrol ediyoruz. Hepsini ayıran en küçük δ'yı da CVXPY ile, iki adımı dönüşümlü tekrarlayarak buluyoruz. İnceleme sırasında bu adımı bütün δ düzlemini tarayan kesin bir aramayla değiştirdik.

1. **Model** (`src/aux_model.py`): iki baralı dizi bileşen ağı. Normal çalışma ve 30 arıza durumu (tip, konum, direnç) için rölenin ölçeceği gerilim ve akımlar.
2. **Bulut:** ölçüm = merkez + H·δ + G·u + n. Burada u ∈ [−1, 1] kaynak belirsizlikleri, |n| ≤ ε ölçüm hatası. Her durum bir zonotop.
3. **Örtüşme kontrolü** (`separated_lp`): "iki bulutta aynı ölçümü veren nokta var mı?" sorusu bir LP. Çözüm yoksa ayrık.
4. **En küçük δ** (`src/aux_signal_toy.py`, CVXPY + Clarabel), dönüşümlü iki adım:
   - (i) δ sabitken her arıza için en iyi ayırma yönü λ (Farkas sertifikası: izdüşümde iki bulut arasındaki boşluğu en büyük yapan yön);
   - (ii) λ'lar sabitken "her arızada boşluk ≥ 0" koşuluyla en küçük |δ|² (karesel program).

   weak_sg için 0,514 pu.
5. **Düzeltme** (`src/review/tac25_design.py`): dönüşümlü yöntem yerel optimumda kalıyordu (gerçek minimum 0,504 pu). δ düzlemi 0,02 pu × 72 açılık ızgarada tarandı, her aday LP ile kontrol edildi. İnvertör akım sınırı doğrusal kısıtlar olarak eklendi (B5, Soru 37).

*Kaynak: `src/aux_model.py`, `src/aux_signal_toy.py`, `src/review/tac25_design.py`; README "What is already here"; REVIEW.md §7 satır 1, 5.*

---

## 41. I2 ve V2 ne demek?

**Kısa cevap:** Negatif bileşen akımı ve gerilimi. Üç fazlı büyüklükler üç parçaya ayrılır: pozitif (normal, dengeli), negatif (ters dönen, dengesizliği gösteren) ve sıfır (üç faz aynı, toprak arızasında). I2 ve V2 normalde neredeyse sıfırdır, dengesiz bir arızada ortaya çıkar.

| Bileşen | Ne demek | Ne zaman görünür |
|---|---|---|
| Pozitif (1): I1, V1 | Normal dönüş yönünde, dengeli üç faz | Her zaman; normal güç akışı |
| Negatif (2): I2, V2 | Dengeli ama ters dönen üç faz | Dengesizlikte, örneğin tek faz toprak arızası |
| Sıfır (0): I0, V0 | Üç faz aynı anda, aynı yönde | Toprak arızalarında |

- δ negatif bileşen akımı olarak basılır: normalde negatif bileşen olmadığı için küçük bir I2 bile kolay görülür ve güç aktarımını bozmaz.
- Yön elemanları (ΔY2 gibi) ΔI2 ile ΔV2 arasındaki açıya bakar.
- "V2'ye kilitli sinyal" (Soru 32): basılan I2'nin ölçülen V2'nin 90° önünde olması; IEEE 2800'ün istediği davranış.

*Kaynak: Soru 29, 32; `results/CIGREMV.md` §3.*

---

## 42. Hocanın araştırması bir sonuç vermiyor mu o zaman?

**Kısa cevap:** Veriyor. Yöntem söz verdiğini tutuyor, ama bizim test ağımızda gerekli değil. Bu bir başarısızlık değil, yöntemin ne zaman işe yaradığına dair bir sınır.

- **Olumlu sonuç:** Yöntem ilk kez EMT'de, sinyal gerçekten enjekte edilerek sınandı ve en kötü durum garantisi tutuyor. Zor A-G arızalarında garantili oran δ olmadan %33, tasarım δ'sının ¾'ünde %100. Yolda gerçek bir sistemin şartları bulundu ve çözüldü: limiter tipi, inverterin kendi çerçevesi, PLL benzeri referans, rölenin hafıza çerçevesi, DC filtresi.
- **Beklenmeyen sonuç:** Bu ağda klasik koruma da arızaları görüyor. Artımlı 50N, sinyal olmadan zor arızaları yakalıyor. Sinyal yalnızca "en kötü gürültüde bile garanti" için gerekiyor. Bedelini ölçü trafolarının doğruluğu belirliyor: nominale yakın doğrulukta bedava, arıza koşulundaki sınıf hatalarında inverterin yaklaşık %93'ü.
- **Asıl önemli nokta:** Test ağı hocanın hedeflediği ortam değil. Hocanın motivasyonu, arıza akımını inverterlerin sınırladığı ve klasik korumanın arızayı göremediği şebekeler. Bizim üç baralı ağda rölenin arkasında topraklı bir senkron kaynak var, bu yüzden 3I0 büyük ve 50N çalışıyor. CIGRE MV gibi inverter ağırlıklı fiderde ise sıfır yanlış açmada hiçbir tek uçlu dedektör %15.8'i geçemedi. Bu sonuç sinyalsiz EMT verisinden; δ enjekte edilerek sınanmadı.
- **Sonraki adım:** Aynı altyapıyla rölenin bulunduğu uçtaki senkron kaynak bir inverterle değiştirilir (tüm kaynaklar inverter) ve adım 3 tekrarlanır. Bu, sunumdaki "yönteminizin hâlâ önemli olabileceği yerler"in karşılığı; dört adımın içinde. **[19 Eki 2026: durum: tüm-invertör şebeke taraması statik modelde yapıldı (results/IBR_GRID_SCREEN.md); I2 bastıran invertörde yön çalışması tamamlandı (PR #57, #58; REVIEW.md §7 satır 56–59; bkz. docs/I2_DIRECTION.md); uzun hatlar sürüyor (docs/LONG_LINES.md: statik model, Q2/Q3 bekliyor); şebeke kurucu (grid-forming) senaryo başlamadı.]**

*Kaynak: `results/STEP3_PILOT.md`, `results/FRAMES.md`, `review/STEP3_STRUCTURED_REVIEW.md`; README "Detection, inverter-rich feeder"; REVIEW.md §7 satır 52–53.*

## 43. Milestone olarak neredeyiz? (19 Ekim 2026)

Sunumda hocaya anlattığımız dört adımın (docs/PLAN.md §2) üçü ve "yönteminizin hâlâ önemli olabileceği yerler"in
ilki bitti; Ekim planına göre yaklaşık dört ay öndeyiz (docs/PLAN.md §5).

| Adım / senaryo | Durum (19 Eki) | Planlanan |
|---|---|---|
| 1 · Tasarım aracı, çok baralı | **bitti** (PR #38–#41) | Kasım |
| 2 · EMT şebekesi, sinyali basan inverter | **bitti** (16 Eki; PR #33–#37) | Ekim |
| 1 → 2 · Tasarlanan δ EMT'de enjekte, vaat edilen ayrışma kontrol | **bitti** (PR #44) | Aralık |
| 3 · Tespit: dedektörler EMT verisinde, en kötü durum eğrisi | **bitti** (18 Eki; PR #44, #56) | Oca–Şub 2027 |
| Senaryo 1 · I₂ bastıran inverter, yön, δ enjekte | **bitti** (19 Eki; PR #57, inceleme #58) | Kas–Ara |
| Senaryo 2 · Uzun hatlar | **sürüyor**: ön kontrol eğriyi 1–2× ile sınırlıyor; kayıtlı ölçüte göre iddia 2×'e kadar tutmuyor (statik, Q1); δ*(k_L) ve EMT yarıları koşuyor | Kas–Ara |
| Senaryo 3 · Şebeke kurucu (grid-forming) inverter | açık; PSCAD'de model gerekiyor | Kas–Ara |
| Hocaya paket ve e-posta | **ertelendi** (18 Eki: şimdilik kendi başımıza); güncel tutuluyor | Kasım |
| Güz raporu | açık | Aralık |
| 4 · Gerçek zaman: kart üzerinde gecikme; makale | açık | Oca–Nis 2027 |
| NAPS 2027'ye gönderim | | Haziran 2027 |

Bugünkü ana bulgu, üç çalışmada da aynı: **δ kararı değil, en kötü durum garantisini satın alıyor**; bedelini ölçü
trafolarının doğruluğu belirliyor (REVIEW.md §7 satır 51–58). Hepsi tek bir üç baralı şebekede, nominal çalışma
noktasında; inverterlerin arıza akımını taşıdığı şebekede tespit hâlâ sınanmadı.

*Kaynak: `docs/PLAN.md` §3–§5; REVIEW.md §7 satır 47–59.*

## 44. Verdiğimiz sözün ne kadarı tutuldu? (19 Ekim 2026)

6 Ekim sunumunda hocaya verdiğimiz söz: yöntemini EMT'de dört adımda test etmek (docs/PLAN.md §2) ve "hâlâ önemli
olabileceği" üç yerde denemek. Toplantıda o da iki şey istedi: PSCAD'i öğrenmek, inverterlerin nasıl çalıştığını
çalışmak (§6).

| Söz | Tutuldu mu | Eksik / sınır |
|---|---|---|
| Adım 1: iki baralı tasarımı çok baralı araca çevirmek | **evet** | radyal şebekeler; 14 baralı örnek yeniden üretilmedi |
| Adım 2: sinyali basan inverterle EMT şebekesi | **evet** | kendi üç baralı PSCAD şebekemiz; onun 14 baralı modeli değil |
| Adım 3: yük ve gürültü altında, onun Kalman filtresi ile öğrenen dedektör, δ'yı her biri bozulana kadar küçültmek | **kısmen** | dedektörler EMT verisinde koştu; ama δ taraması yapılmadı, çünkü gerçekçi gürültüde her dedektör pilotun 20 zor senaryosunu δ olmadan buldu; yerine en kötü durum eğrisi ölçüldü. D2 onun MMKF'si değil, "Pirani ve diğerleri anlamında, röleye taşınmış" bir uyarlama |
| Adım 4: dedektör gömülü kartta, bir çevrim içinde | **hayır** | başlanmadı (Oca–Nis 2027) |
| Senaryo 1: I₂ bastıran inverter | **evet** | yön için; δ enjekte edilmiş EMT (PR #57) |
| Senaryo 2: uzun hatlar | **sürüyor** | temel şebekenin yük akışı eğriyi 2× ile sınırlıyor; statik sonuç "tutmuyor", EMT bekliyor |
| Senaryo 3: şebeke kurucu (grid-forming) inverter | **hayır** | PSCAD'de model yok; onun Baeckeland modeli istenmedi |
| PSCAD'i öğrenmek | **evet** | Python'dan sürülen kendi şebekelerimiz, 600'den fazla koşu |
| İnverterleri çalışmak | **kısmen** | ortalamalı grid-following modeli kurarak; yazılı not yok, grid-forming yok |
| Sonuçları ona götürmek | **henüz değil** | paket hazır ve güncel (docs/notes/step3_for_taylor.md), 18 Ekim'de ertelendi |

Özet: dört adımın ikisi tam, biri kısmen, biri hiç; üç senaryonun biri tam, biri sürüyor, biri hiç. Hepsi tek bir
küçük şebekede, nominal çalışma noktasında. Sözün "onun modelinde, inverterlerin arıza akımını taşıdığı yerde"
kısmı tutulmadı; sözün karşılığı olan sonuçlar da henüz ona gitmedi.

*Kaynak: `docs/PLAN.md` §2, §5, §6; `docs/STEP3.md`; REVIEW.md §7 satır 47–59.*

## 45. Hangi devreleri (şebekeleri) denedik? (31 Ekim 2026)

İki tür devre var: başkalarının hazır EMT verisi (biz koşmadık, sinyal yok) ve PSCAD'de kendi kurduğumuz şebekeler
(kendi inverterimizle; δ'yı içine basabiliyoruz).

**Hazır veri, δ yok:** 110 kV güçlü şebeke ve inverterli 20 kV CIGRE MV fideri (EvEMTBench). Öğrenen dedektör,
menzil (reach), yön ve inverter açması burada tarandı; δ ayrıca statik modelde denendi.

**PSCAD'de kendi şebekelerimiz:**

| Şebeke | Kuruluşu | Ne denendi |
|---|---|---|
| İki baralı | kaynak, hat, inverter | inverterin ilk testi; δ'nın ilk kez EMT'ye basılması |
| Üç baralı (asıl şebeke) | zayıf kaynak (bara L), hat L1, inverter ve yük (bara R), hat L2, yük (bara S); röle L'de, L1'e bakıyor; 20 kV | adım 3 (tespit, δ enjekte); I₂ bastıran inverter ve yön; uzun hatlar (L1 ve L2 1, 1.5, 2 katına uzatıldı) |
| KIUC (hocanın NREL raporu) | şebeke kaynağı, eşdeğer hat, bara 1 (hidro jeneratör açık/kapalı), 4.6 millik hat 2, bara 2'de 15 MVA inverter; röleler R1 ve R2; 57.1 kV | raporun bulgusunun tekrarı; I₂ modları (bastırılmış, IEEE 2800 K = 5); FRT; iki akım sınırlayıcı; set testi ve δ |

Her şebekede hatalar: faz-toprak (A-G) ve faz-faz (B-C), hattın farklı noktalarında, birkaç arıza direnciyle.

**Denenmeyen:** şebeke kurucu (grid-forming) inverter, hocanın 14 baralı modeli ve 2 katından uzun hatlar.

*Kaynak: `docs/KIUC.md` §1; `docs/LONG_LINES.md`; `docs/STEP3.md`; `src/pscad_network.py`.*

## 46. Hocanın verdiği siteden (NREL raporu) hangi devreyi aldık? (1 Kasım 2026)

Raporda (osti.gov/biblio/3011876, NREL/TP-5D00-94430) **tek bir test devresi** var: KIUC (Kauai) iletim sisteminin
küçültülmüş hâli (Şekil 21 ve 41). Onu aldık: 57.1 kV, şebeke kaynağı ve eşdeğer hat, bara 1'de 7.5 MVA hidro,
4.6 millik hat, bara 2'de 15 MVA inverter, iki uçta röle. Sayılar raporun Tablo 14–15'inden. Raporun vermediği üç
değeri (hidronun reaktansı, iki trafonun reaktansı) varsaydık ve duyarlılığını ölçtük. Raporun PSCAD dosyaları
raporda yok; devreyi tablolardan kendi PSCAD'imizde yeniden kurduk, raporun kendi inverteri yerine bizim inverterimizle.

Raporun içinden yapılan: I₂ bastırılmış ve IEEE 2800 (K = 5) modları, akım sınırlayıcı, 32Q/32QG yön elemanı, FRT.
Yapılmayan: grid-forming inverterler (droop ve VSM), momentary cessation, yavaş/hızlı kontrolcü ayarları, mesafe
(mho, quad), 87L, FID ve TD21/TD32 elemanları.

Üç baralı ve iki baralı şebekeler raporla ilgili değil; onları link gelmeden önce kendimiz kurmuştuk.

*Kaynak: `docs/KIUC.md` §1; raporun §3.1 ve §4.2'si.*

## 47. Hangi devreleri neden seçtik, hepsi tek inverterli mi? (3 Kasım 2026)

**Evet: PSCAD'de kendimiz kurduğumuz her devrede tek inverter var**, o da grid-following (bizim modelimiz). İki
inverterli tek sistem CIGRE MV, ama o hazır veri: biz koşmadık, δ basamıyoruz. Hiçbir devrede grid-forming yok.

| Devre | Inverter | Neden seçtik |
|---|---|---|
| 110 kV TestGrid (hazır veri) | yok (iki 30 GVA şebeke) | öğrenen dedektörün ilk denendiği güçlü şebeke |
| CIGRE MV 20 kV (hazır veri, EvEMTBench) | 2 × 15 MVA grid-following (bara 3 ve 14) | inverterli bir fiderde aynı sonucun tutup tutmadığı |
| İki baralı (PSCAD) | 1 grid-following | inverter modelini ve δ basmayı denemek için en basit devre |
| Üç baralı (PSCAD, asıl şebeke) | 1 grid-following (+ yükler) | deck'teki dört adımın şebekesi: zayıf kaynak, röle, adım 3, I₂, uzun hatlar |
| KIUC (PSCAD, NREL raporu) | 1 grid-following (15 MVA) + 7.5 MVA hidro (senkron makine) | hocanın gönderdiği rapor; 20 Ekim istekleri: sert olmayan kaynak, değerleri yayınlanmış gerçek sistem |

Tek inverterin nedeni: hocanın yöntemi δ'yı bir inverter için tasarlıyor, tek inverterde δ'nın etkisi ayrılabiliyor;
KIUC'ta da raporun kendisi tek inverterli. (Bu gerekçe bizim çıkarımımız, belgelerde ayrıca yazılı bir karar yok.)

**Eksik:** 20 Ekim toplantısı tam bunu istedi: hepsi inverter olan sistem, yarı grid-forming yarı grid-following,
ve internette hazır çok inverterli sistemler (2, 7 inverterli…). Bunların hiçbiri henüz yapılmadı.

*Kaynak: `results/CIGREMV.md` tablo "Sources"; `docs/KIUC.md` §1; `docs/meetings/2026-10-20_biweekly.md`; Q45–46.*

## 48. Eski devrelerden mi devam ediyoruz? Hocanın şimdiki isteği farklı (3 Kasım 2026)

Hayır, eski devreler (TestGrid, CIGRE MV, iki ve üç baralı) bundan sonrasının temeli değil; sadece geçmiş iş.
Temel, 20 Ekim toplantısındaki istekler:

| Hocanın isteği | Durum |
|---|---|
| Sert olmayan kaynakla hata simülasyonu | kısmen: KIUC'ta raporun sert olmayan kaynak seçeneği var, asıl hedef inverterli sistem |
| Hepsi inverter olan sistem, bir kısmı GFM bir kısmı GFL | yapılmadı |
| Hepsi GFM: önce dengede çalışıyor mu, sonra hata | yapılmadı |
| Yarı GFM yarı GFL sistem | yapılmadı |
| İnternette hazır sistemler (2, 7 inverterli…), gerekirse mail | yapılmadı |
| Devrelerin nereden geldiği slaytta | yapıldı (KIUC deck'i) |
| Raporu gözden geçir | yapıldı |

Eksiklerin hepsi grid-forming inverter modeline ve çok inverterli bir sisteme bağlı. Önce internette hazır sistem
aranmalı; hangi sistemi kuracağımızı o belirler.

*Kaynak: `docs/meetings/2026-10-20_biweekly.md`.*

## 49. Optimizasyonda birden fazla inverter var mı, veri aynı şekilde üretilebilir mi? (3 Kasım 2026)

**Optimizasyon (`src/network.py`):** şebekeye istenen sayıda inverter konabiliyor; her biri belirsiz bir akım
kaynağı ve belirsizlik kümeleri toplanıyor (Minkowski toplamı). Ama tasarım araması (`min_delta`) tek bir sinyal
basan inverter için yazılmış; birkaç inverterin birlikte tasarımı yok. Bütün inverterler grid-following; grid-forming
model yok.

**Veri üretimi (`src/pscad_network.py`):** kurucu her inverter için aynı bloğu (üç kontrollü akım kaynağı ve
denetleyici) kuruyor; I₂ çalışmasında üç inverterli EMT koşuldu (bir asıl, iki yük-inverter). Yani birden fazla
grid-following inverterli veri aynı yolla üretilebiliyor. Sınır: her devrede en az bir senkron kaynak gerekiyor
(topraklama ona bağlı, grid-following inverterler gerilimi ondan alıyor). Hepsi inverter olan sistem için
grid-forming inverter modeli lazım, o yok.

*Kaynak: `src/network.py` (`IBR`, `affine_case`, `min_delta`); `src/pscad_network.py`; `src/i2dir_emt.py`.*

## 50. Karşılaştırabileceğimiz çok inverterli hazır sistem var mı? Hocanın kullandığı var mı? (3 Kasım 2026)

**Var, hocanın kendi sistemi: IEEE 14 baralı şebeke.** İki makalesinde kullanıyor:

1. **Geometry of Distance Protection (2025), optimizasyon tarafı:** statik model, CVXPY. Senkron kaynaklar bara
   1, 3, 5, 14'te; inverterler 2, 4, 7, 8, 12'de (5 inverter); yükler 6, 10, 11, 13'te. Röle bara 2'de, 2-3 hattında.
   §VI-D'de bütün kaynakları inverter yapıyor: **7 inverter** (toplantıdaki "7 inverterli" muhtemelen bu). Önce
   bütün inverterler aynı sinyali basıyor (Şekil 5), sonra her inverter farklı sinyal basıyor (ADMM): sinyalin
   büyüklüğü ≈ 4.35, en iyi ızgara noktasından %4 küçük. Bu sayıları kendi optimizasyonumuzla tekrar edip
   karşılaştırabiliriz.
2. **Reachability (2026, Baeckeland ile), EMT tarafı:** Simulink modeli; 14 baralı şebekede **5 grid-forming
   inverter** (bara 1 ve 4'te dVOC, 2 ve 5'te droop, 3'te VSM), 12 yük; 3. hattın ortasında faz-faz hata, 100 ms;
   röle bara 2'de. İnverter parametreleri Baeckeland, Yang & Seo (2026) Tablo III'te, sonuçları Şekil 22'de. Model
   dosyası yayınlanmamış; Baeckeland hocanın ortak yazarı.

Hat verisi: Geometry makalesi Baeckeland'ın 2022 doktora tezinin Tablo 3.1'ini kullanıyor (tez internette
bulunamadı); Baeckeland 2026 standart IEEE 14 bara verisini aynen aldıklarını söylüyor.

**Yedek:** NREL PyPSCAD (github.com/NREL/PyPSCAD): ücretsiz PSCAD grid-following/grid-forming modelleri; hepsi
inverter olan IEEE 9 bara, grid-forming'li 39 bara, Maui 3 bara. Sonuçları kararlılık üzerine, koruma üzerine değil.

*Kaynak: `papers/Taylor_2025_Geometry_of_Distance_Protection.pdf` §IV-C, §VI-D;
`papers/Taylor_2026_Reachability_Time_Domain_Distance_Protection.pdf` §V; `papers/notes/F_taylor_tac_and_gfm_model.md`.*

## 51. NREL nedir, hocanın gönderdiği raporun amacı ne? (3 Kasım 2026)

**NREL:** National Renewable Energy Laboratory. ABD Enerji Bakanlığı'na bağlı, Colorado'daki devlet
araştırma laboratuvarı; güneş, rüzgâr ve şebekeye bağlı inverterler üzerine çalışıyor.

**Rapor:** NREL/TP-5D00-94430 (Kasım 2025), "A Comprehensive Study of the Impact of Inverter-Based Resource (IBR)
Modeling and Control on Protection Relay Elements" (osti.gov/biblio/3011876).

**Amacı, iki soru:**
1. Hatayı jeneratör yerine inverter beslediğinde röleler (mesafe, yön/32Q vb.) hâlâ doğru karar veriyor mu?
2. İnverteri nasıl modellediğin ve kontrolünü nasıl ayarladığın (grid-following / grid-forming, akım sınırı, I₂
   kontrolü) bu cevabı değiştiriyor mu?

**Nasıl:** PSCAD'de GFL ve GFM inverter modelleri kuruyorlar ve bunları KIUC'un (Kauai, Hawaii) 57.1 kV iki baralı
gerçek hattında hata altında röle elemanlarına karşı deniyorlar. Her seferinde tek inverter var; GFL ile GFM'yi
karıştırmıyorlar.

**Bize ne söylüyor:** İnverter I₂'yi bastırırsa yön elemanı (32Q) karar veremiyor; IEEE 2800'e göre I₂ basarsa doğru
karar veriyor. Bunu kendi inverterimizle tekrar ettik (sunumun 5. ve 6. slaytı). Hocanın raporu göndermesinin sebebi:
"oradaki değerleri deneyin", yani KIUC'u kurup kendi modlarımızı denemek.

*Kaynak: NREL/TP-5D00-94430 §1, §2.2, §3.1; `docs/KIUC.md`.*

## 52. Hocanın 20 Ekim isteklerinden kaçını yaptık? (3 Kasım 2026)

`docs/meetings/2026-10-20_biweekly.md`'deki istekler:

| istek | durum |
|---|---|
| Hata simülasyonu yapacak bir sistem | **yapıldı**: KIUC PSCAD'de, 143 koşu (PR #65) |
| Raporu gözden geçir (NREL) | **yapıldı**: KIUC'u kurduk, bulgusunu kendi inverterimizle tekrar ettik |
| Slaytlara devrelerin nereden geldiğini yaz | **yapıldı**: sunumda her devre slaytında nereden / nedir / ne işe yarar |
| Hazır çok inverterli sistemler bul | **kısmen**: Taylor'ın 14 baralı ağı (optimizasyonda Şekil 5 tekrarlandı, PSCAD'de yok), Reachability makalesi, NREL PyPSCAD bulundu; e-posta atılmadı |
| Sert (stiff) olmayan kaynak | yapılmadı: `docs/KIUC_MULTI.md` ada durumları (şebeke kapalı) |
| Hepsi inverter, bir kısmı GFM bir kısmı GFL | yapılmadı: KIUC_MULTI M5-island |
| Hepsi GFM: önce denge, sonra hata | yapılmadı: KIUC_MULTI M5-allGFM (B1 denge kontrolü) |
| Yarı GFM yarı GFL | yapılmadı: KIUC_MULTI M5-mixR2 / M5-island |

Hocanın "GFL'nin iç ve dış döngüsü var" cümlesi bir iş değil, açıklama; bizim GFL modelimiz ortalama (averaged).

Kalan dört istek tek planda: önce raporun grid-forming inverteri (Adım A), sonra KIUC'a 3–5 inverter (Adım B). Plan
yazıldı ve incelendi (PR #70); kurulum henüz başlamadı.

## 53. Sunumdaki "143 koşu" ne, neden ve nasıl yaptık? (3 Kasım 2026)

**Koşu:** PSCAD'de devreyi bir kez baştan sona simüle etmek (0.5 s'lik bir simülasyon; hata 0.30 s'de başlıyor, 0.10 s sürüyor).

**Neden:** raporun bulgusunun ("I₂ bastırılırsa yön rölesi karar veremez, IEEE 2800 ile doğru karar verir") bizim
inverterimizle de tutup tutmadığını görmek; tek bir hatayla değil, farklı hata yerleri ve tipleriyle.

**143 nereden geliyor:** her grup 13 koşu = 1 normal çalışma (hatasız; inverter doğru çalışıyor mu kontrolü) + 12 hata
(Hat 2'de 3 yer: %5, %50, %80 × 2 tip: A-toprak ve B-C × 2 hata direnci: 0.01 ve 5 Ω).
- 9 grup × 13 = 117: R2 rölesi (hidro kapalı / açık), R1 rölesi (ileri ve geri yönde), her biri bastırılmış ve IEEE
  2800 modlarında; bir de P 1.0 çalışma noktası.
- 2 grup × 13 = 26: farklı akım sınırlayıcıyla (LIM 1, faz akımını 1.2 pu'da tutuyor) tekrar.

**Nasıl:** `src/kiuc.py` Python'dan PSCAD'i kullanarak (mhi.pscad) devreyi kuruyor, her koşunun ayarını değiştirip
çalıştırıyor ve sonuçları okuyor. Rölenin kararı, hatadan 2–3 çevrim sonraki akım ve gerilimden hesaplanıyor. Aynı
hata basit statik modelde de çözülüyor; EMT ile statik model her rapor elemanı kararında aynı çıktı.

*Kaynak: `docs/KIUC.md` Q2 sonucu; `results/network/kiuc_q2.json`, `kiuc_q2_lim1.json`.*

## 54. Sunumdaki "ikisi de" ve "bastırılmış" ne demek? (3 Kasım 2026)

İnverterin hata sırasında negatif-bileşen akımı (I₂) için iki ayarı var:
- **Bastırılmış (suppressed, "no I₂"):** inverter I₂ hiç vermiyor. Rölenin yön elemanı (32Q) I₂ ile çalıştığı için hiçbir
  şey göremiyor ve karar veremiyor.
- **IEEE 2800:** ABD standardının istediği gibi inverter I₂ veriyor (I₂ = K·V₂, K = 5, V₂'nin 90° önünde), bir
  jeneratör gibi. Röle yönü doğru buluyor.

"İkisi de" = aynı 13 koşuluk test önce bastırılmış, sonra IEEE 2800 ayarıyla koşuldu (13 + 13 = 26). İki ayar da
raporda var; tek değişen bu ayar. Sunumun 143 koşu tablosunda artık "no I₂, then IEEE 2800" yazıyor.

## 55. Hepsi inverter olan sistemi çizdik mi? (3 Kasım 2026)

Hayır. KIUC'ta tek inverter var; yanında şebeke kaynağı (EQ) ve hidro jeneratör duruyor. "Hidro kapalı" durumda bile
şebeke kaynağı açık, yani hiçbir koşu hepsi inverter değil. Hepsi inverter olan sistem `docs/KIUC_MULTI.md`'de
planlı (M5-island: 2 GFM + 3 GFL, M5-allGFM: 5 GFM; şebeke kapalı, BUS1'de yük ve topraklama), ama ne PSCAD'de
kuruldu ne çizildi. Önce grid-forming inverter (Adım A) gerekiyor, çünkü şebeke kapalıyken gerilimi ve frekansı
tutacak bir kaynak lazım; grid-following inverter tek başına bunu yapamaz.

## 56. "IEEE 2800'de inverter jeneratör gibi davranıyor" ne demek? (3 Kasım 2026)

Senkron jeneratör dengesiz bir hatada **kendiliğinden** I₂ verir: içinde negatif-bileşen reaktansı X₂ var, gerilimde
V₂ oluşunca ondan I₂ = V₂ / X₂ büyüklüğünde, V₂'nin 90° önünde bir akım akar. Röleler (32Q) yıllardır buna göre
ayarlanıyor: "I₂ V₂'nin önündeyse hata ileride".

İnverterde böyle bir şey kendiliğinden yok; ne vereceğini yazılım belirler. IEEE 2800 (ABD standardı, 2022) inverterden
aynı davranışı ister: I₂ = K·V₂, V₂'nin 90° önünde. Bizim K = 5 değeri X₂ = 1/5 = 0.2 pu'luk bir jeneratör gibi
demek. Röle farkı görmez ve doğru karar verir.

Farkı: yalnız I₂ tarafında jeneratör gibi. İnverterin akımı 1.2 pu'da sınırlı, jeneratör ise 5–10 katı verebilir.
Bastırılmış modda (I₂ = 0) inverter bu davranışı hiç göstermez; röle bu yüzden karar veremiyor.

## 57. PSCAD'de componentleri nasıl yerleştiriyoruz, ayarları nasıl veriyoruz? (3 Kasım 2026)

Elle değil, Python'dan: PSCAD'in kendi kütüphanesi `mhi.pscad` (Python 3.7) açık PSCAD'e bağlanıyor ve elle
yapılan her şeyi komutla yapıyor (`src/pscad_inverter.py`, `src/pscad_network.py`).

1. **Bağlan, proje aç:** `pscad = mhi.pscad.application()`, `prj = pscad.create_case(yol)`, `c = prj.canvas("Main")`.
2. **Component koy:** `c.create_component("master:resistor", x, y, R="0.5 [ohm]")`. İlk kısım kütüphanedeki adı
   (`master:` = PSCAD'in Master Library'si), x, y ızgaradaki yeri (bir kare = 18 piksel), geri kalanı ayarları.
   Ayarlar, elle çift tıklayınca açılan penceredeki alanların aynısı: kaynak için `Vm="20.0 [kV]"`,
   `F="60.0 [Hz]"`, endüktans için `L="0.01 [H]"`.
3. **Bağla:** iki ucu aynı isimli düğüm etiketine (`master:nodelabel`) koyunca PSCAD onları birbirine bağlı sayıyor;
   sinyaller için `master:datalabel`. Okunabilir çizimde (`src/pscad_view.py`) gerçek teller kullanılıyor.
4. **İnverter:** PSCAD'de hazır yok; kendi componentimizi tanımlıyoruz: girişleri, çıkışları ve davranışını yazan
   Fortran kodu. Ayarları (15 MVA, 1.2 pu, K = 5...) bloğun girişlerine `master:const` sabitleri olarak bağlanıyor;
   çizimdeki yeşil etiketler bunlar.
5. **Çalıştır, oku:** `prj.parameters(time_duration="0.5", time_step="10")`, `prj.run()`; çıktı dosyaları Python'da
   okunup rölenin kararı hesaplanıyor.

Elle: Master Library'den sürükle bırak, çift tıklayıp ayarları yaz, uçları tel ile birleştir. Aynı işlemler; Python
yalnızca yüzlerce koşuyu otomatik yapmak için.

## 58. PSCAD'de devreyi elle nasıl kurarız? (3 Kasım 2026)

İlk deneme için en basit devre: kaynak → direnç → toprak.
1. **Yeni proje:** File → New → Case; projeye çift tıklayınca boş çizim sayfası (Main) açılır.
2. **Parça koy:** üstteki Components sekmesinden (ya da boş sayfaya sağ tıklayıp) Sources → üç fazlı kaynak, Passive
   → Resistor, bir de Ground; tıklayıp sayfaya bırak. Döndürmek için parça seçiliyken Ctrl+R.
3. **Ayar ver:** parçaya çift tıkla, açılan pencereye değeri birimiyle yaz (`0.5 [ohm]`, `20 [kV]`, `60 [Hz]`), OK.
4. **Bağla:** Wire (tel) aracıyla bir uca tıkla, diğer uca tıkla, sağ tıkla bitir. Uçlar üst üste gelince de bağlanır.
5. **Ölç:** Meters'tan ampermetre (Ammeter) ya da voltmetre koy, adını ver; ölçümü bir Output Channel'a bağla, kanala
   sağ tıklayıp grafiğe ekle.
6. **Çalıştır:** yeşil Run tuşu; simülasyon bitince grafik dolar.

Bizim inverter kendi componentimiz; elle kurarken onu Python'un oluşturduğu projeden kopyalamak en kolayı.
Tam menü isimleri PSCAD sürümüne göre biraz değişebilir; ekranda birlikte bakarak (teach mode) öğrenmek planlı.

## 59. PSCAD çizimindeki VLA, VLB, VLC, VLG röle mi? (3 Kasım 2026)

Hayır, bunlar voltmetre (VT): BUS2'de her fazın toprağa göre gerilimini ölçüyorlar (VLA, VLB, VLC); VLG, hatların toprak
dönüş yolunun gerilimi. Hemen solundaki "Relay R2 / CT" etiketli üç ampermetre (IL_A, IL_B, IL_C) Hat 2'nin akımını
ölçüyor. PSCAD'de röle diye bir parça yok: PSCAD rölenin göreceği gerilimi ve akımı kaydediyor, rölenin kendisi
(32Q yön elemanı, artımsal eleman) koşudan sonra Python'da bu kayıtlardan hesaplanıyor (`src/kiuc.py`,
`src/step3_frontend.py`). Gerçek bir röle de aynısını yapar: VT'den gerilimi, CT'den akımı alır, kararı içinde hesaplar.

## 60. "Fault here" derken neyin arızası? (3 Kasım 2026)

Hattın **kısa devresi**: Hat 2'de iletkenin toprağa ya da başka bir faza değmesi (gerçekte ağaç dalı, yıldırım, kopan
tel, kırılan izolatör). İki tip deniyoruz: **A-toprak** (A fazı toprağa değiyor, en sık görülen) ve **B-C** (iki faz
birbirine değiyor). Hata direnci 0.01 Ω (tam kısa devre) ya da 5 Ω (dokunma direnci var).

PSCAD'de: Hat 2 F noktasında ikiye bölünüyor (part 1, part 2; F, BUS2'den %5, %50 ya da %80 uzaklıkta). F'nin altında
bir anahtar (breaker) duruyor; anahtar 0.30 s'de kapanıp A fazını direnç üzerinden toprağa (ya da B'yi C'ye)
bağlıyor, 0.10 s sonra açılıyor. Anahtarı zamanlayan küçük blok (timed breaker logic) en alttaki. Rölenin işi bu kısa
devreyi görüp yönünü bulmak.

## 61. PSCAD'de röle yok mu? (3 Kasım 2026)

*[16 Kasım 2026 düzeltmesi: aşağıdaki "raporun baktığı eleman PSCAD'de hazır yok" iddiası **yanlış**. PSCAD'in Master
Library'sinde hazır bir negatif-bileşen yön elemanı var (`dir_neg32`); kontrol etmeden yazmıştım. Ayrıca "röle yok,
ampermetre/voltmetre var" anlatımı 3 Kasım toplantısında yanlış anlaşıldı. Güncel durum: soru 67.]*

PSCAD'in kütüphanesinde koruma bileşenleri var (aşırı akım, mesafe rölesi gibi); biz kullanmadık, bilerek:
1. Raporun baktığı eleman, SEL'in negatif-bileşen yön elemanı (32Q/32QG, a2, k2, pickup ayarlarıyla); bunu biz
   raporun tarifinden Python'da yazdık (`src/kiuc.py` `dir32q`). Yanına kendi artımsal elemanımızı ve hocanın küme
   testini koyuyoruz; bunlar hiçbir kütüphanede yok.
2. Aynı röle kodu hem statik modelde hem PSCAD kayıtlarında çalışıyor; "statik = EMT" karşılaştırması bu yüzden
   mümkün.
3. Kayıtlar bir kez alınıyor; rölenin ayarı değişince PSCAD'i yeniden koşmak gerekmiyor.

Rapor da benzerini yapıyor: PSCAD'den dalga şekillerini COMTRADE dosyası olarak kaydedip (480 Hz ve 10 kHz) röle
modellerine veriyor.

## 62. Python'daki röle gerçek röleyle aynı sonucu mu veriyor? (3 Kasım 2026)

**Bunu iddia etmiyoruz; kanıtlamadık.** Bizimki gerçek SEL-411L değil, onun 32Q/32QG yön elemanının **modeli**:
raporun verdiği denklem (z2 = Re[V2 (I2 ∠Z1L)*] / |I2|²) ve SEL'in varsayılan ayarları (a2 0.1, k2 0.2, 3I2 pickup
0.1 pu), kendi filtremizle (bir çevrimlik DFT, mimic filtre, 2–3 çevrim pencere).

- **Aynı olanlar:** elemanın mantığı ve ayarları; genel bulgu (bastırılmış I₂ → karar yok, IEEE 2800 → doğru) raporla
  aynı çıkıyor.
- **Farklı olabilecekler:** gerçek rölenin filtreleri, zamanlaması (kaç çevrimde karar verdiği) ve bizim modellemediğimiz
  ek denetim mantığı. Raporun vaka vaka röle çıktılarıyla karşılaştırmadık.
- **"Statik = PSCAD"** iki veri kaynağında aynı röle modelini karşılaştırıyor; gerçek röleyle karşılaştırma değil.

Rapor da gerçek cihaz değil, kayıtları (COMTRADE, 480 Hz ve 10 kHz) koruma elemanlarına ve röle modeline veriyor
(rapor §4, §5). Gerçek röleyle sınamak için kayıtları COMTRADE olarak verip bir röle test setine ya da SEL'in
yazılımına oynatmak gerekir; yapmadık. Sunumdaki ifade: "our model of the report's relay element (SEL 32Q)".

## 63. İnverter slaytındaki P, Q ve "fault ride-through K₁" ne? (3 Kasım 2026)

**P ve Q (çalışma noktası):** P aktif (gerçek) güç, Q reaktif güç. "pu" inverterin anma gücünün (15 MVA) payı:
P 0.25 pu = 3.75 MW, Q 0.15 pu = 2.25 Mvar. İnverter hatadan önce gücünün dörtte birinde çalışıyor; değer raporun
Şekil 16'sından.

**Fault ride-through (FRT), K₁:** hata sırasında inverterin şebekeden kopmayıp çalışmaya devam etmesi ve gerilimi
desteklemesi. Bizim inverterde gerilim (|V1|) 0.9 pu'nun altına düşünce reaktif akım artıyor:
IQ = IQ0 + K₁ (0.9 − |V1|), en fazla 1.2 pu; yer açmak için aktif akım kısılıyor. K₁ = 4: gerilim 0.1 pu düştükçe
0.4 pu daha fazla reaktif akım. IEEE 2800 K için 2–6 aralığı veriyor; rapor değer vermediği için 4'ü biz seçtik
(raporun Şekil 16'sını tutturuyor). Bu pozitif bileşen için; I₂ kuralı (K = 5) ayrı.

## 64. Fazladan inverter koyunca gerilim neden yükseliyor? Hangi tip inverterleri koyduk? (3 Kasım 2026)

**Tip:** eklenen inverterlerin hepsi Devre 1'deki ile aynı: `gfl_avm`, bizim ortalama (averaged) **grid-following**
inverterimiz, 15 MVA, aynı ayarlar (P 0.25 / Q 0.15 pu, akım sınırı 1.2 pu, FRT K₁ = 4, iki I₂ modu). Grid-forming
inverter henüz yok; KIUC_MULTI Adım A'da kurulacak.

**Gerilim:** her inverter şebekeye güç basıyor; akım hatların empedansından geçerken inverter tarafındaki gerilimi
yükseltiyor (ΔV ≈ R·P + X·Q). En büyük pay reaktif güçten (Q), çünkü hatlar çoğunlukla reaktif (X > R). Statik model,
hatadan önce:

| | 1 inverter | 3 inverter | 5 inverter |
|---|---|---|---|
| BUS2, Q 0.15 (bizim ayar) | 1.019 | 1.058 | 1.090 |
| BUS2, Q 0 (karşılaştırma) | 1.008 | 1.025 | 1.041 |

Yani yükselişin çoğu, her inverterin sabit Q 0.15 basmasından. Gerçek inverterler gerilim yükselince Q'yu azaltır
(volt-var kontrolü, IEEE 2800); bizim inverterlerde bu yok, Q sabit. Q 0 ile yalnız gerilime baktık; röle kararlarını o durumda koşmadık.

## 65. Neden Q 0.15 pu? (3 Kasım 2026)

Rapordan: P 0.25 / Q 0.15 pu, raporun Şekil 16'sının ve yavaş/hızlı denetleyici vakalarının çalışma noktası
(`docs/KIUC.md` §1). Devre 1'de raporla karşılaştırabilmek için aynısını aldık. Çok inverterli devrelerde her eklenen
inverteri aynı noktaya koyduk (`docs/KIUC_MULTI.md`, ön kayıt); bu bizim seçimimiz, raporun değil. Sonucu: 3 ve 5
inverterde gerilim 1.06 ve 1.09 pu. Q = 0 ile 1.03 ve 1.04 olurdu; röle kararlarını o durumda koşmadık.

## 66. Röle: ne kullandık, nerede ve nasıl ölçüyor? (3 Kasım 2026, toplantıda hocanın sorusu)

**Ne:** raporun KIUC rölesi SEL-411L (her barada bir tane; SEL-T400L da var). İçindeki elemanlardan yalnız birini
modelledik: **negatif-bileşen yön elemanı 32Q** (faz-faz hataları) / **32QG** (toprak hataları). Mesafe (21), diferansiyel
(87), 32V vb. yok. Rapor da röleyi kendisi MATLAB'da, röle kılavuzundan modellemiş; saha verisi ve ticari röleyle
doğrulamış (rapor özet). Bizimki raporun denkleminden Python'da yazılmış, doğrulanmamış bir model (`src/kiuc.py` `dir32q`).

**Nerede ölçüyor (R2):** BUS2'de. CT: Hat 2'nin BUS2 ucunda, BUS2'den Hat 2'ye akan üç faz akımı (PSCAD'de IL_A..C).
VT: BUS2'nin faz-toprak gerilimleri (VLA..C; VLG dönüş yolu). Rapordaki R2 de aynı yer ve yön (§4, "from Bus-2 to Bus-1").

**Nasıl karar veriyor:**
1. Dalga şekilleri örnekleniyor, bir çevrimlik pencereden fazör çıkarılıyor.
2. Simetrili bileşenler: V2, I2 (ve I1, I0).
3. Denetim: 3|I2| > 0.1 pu, |I2| > 0.1 |I1| (a2), toprak hatasında |I2| > 0.2 |I0| (k2). Biri tutmazsa **karar yok**
   (I₂ bastırılınca olan budur).
4. z2 = Re[V2 · (I2 · 1∠Z1L)*] / |I2|² (rapor denklem 39). Hata öndeyse röle arkasındaki kaynağın negatif-bileşen
   empedansını görür, z2 negatif çıkar; arkadaysa hattı ve karşı ucu görür, z2 pozitif.
5. z2 < Z2F → ileri, z2 > Z2R → geri (Z2F, Z2R = |Z2L|/2 ∓ ε).

**Raporun röle modelinden farklarımız (açıkça söylenmeli):**
| | rapor | biz |
|---|---|---|
| örnekleme | 8 örnek/çevrim (480 Hz COMTRADE) | 128 örnek/çevrim |
| fazör filtresi | bir çevrimlik kosinüs filtresi, sanal kısım çeyrek çevrim gecikmeli kosinüs | bir çevrimlik tam DFT (kosinüs + sinüs) |
| akım filtresi | — (raporda yazılı değil) | mimic filtre (Hat 2'nin X/R'si) |
| eşikler | \|Z2L\|/2 ∓ ε + "ek güvenlik hesapları" | yalnız \|Z2L\|/2 ∓ 0.1 \|Z2L\| |
| zaman | ilk üç çevrim | hata anı biliniyor; 2–3 çevrim sonrası pencereler |
| doğrulama | saha verisi + ticari röle | yok |

Sıradaki: rölemizin ön ucunu raporunkine benzetmek (8 örnek/çevrim, kosinüs filtresi) ve mevcut PSCAD kayıtlarında
kararların değişip değişmediğine bakmak; yeni PSCAD koşusu gerekmez.

## 67. PSCAD'de hangi röle parçaları var, bize hangisi uygun? (16 Kasım 2026)

Kaynak: bilgisayardaki `C:\Program Files (x86)\PSCAD50\master.pslx`, "Protection: Relays and Instrument
Transformers" sayfası (tanım adları dosyadan okundu).

| ne | PSCAD parçası |
|---|---|
| ölçü trafoları | CT (JA modeli, `ct_double`), PT (`pt1`), CCVT (`ccvt1`) |
| fazör / bileşen | FFT, `seq_filter` (Sequence Filter) |
| aşırı akım (50/51) | `over_current`, `itoc51` (Inverse Time Over Current) |
| mesafe (21) | `l2g_imp`, `l2l_imp` (empedans hesabı), `mho_circle`, `trip_polygon`, `apple21`, `lens21` |
| **yön (32Q)** | **`dir_neg32` (Negative sequence directional element)** |
| diferansiyel (87) | `dscd87` (Dual Slope Current Differential) |
| salınım (68) | `oos_mho68`, `oos_lens68`, `oos_poly68` |
| kesici / hata | `breaker1`, `tfault` (Timed Fault Logic), `tpflt` (Three Phase Fault) |

Gerçek bir röle = CT/VT → fazör → eleman (ayarlarıyla) → trip sinyali → kesici. Hocanın istediği: önce bunu küçük bir
devrede kurup ayarlamayı öğrenmek. Plan: (1) tek kaynak + hat + yük + hata, CT → FFT → aşırı akım rölesi (51) → kesici;
ayarlar: pickup ve zaman; (2) aynı devrede mesafe rölesi (mho, erişim ayarı); (3) `dir_neg32` yön elemanı ve ayarları;
sonra KIUC'a geri dönüp Python modelimizi PSCAD'in kendi `dir_neg32` elemanıyla karşılaştırmak.

## 68. Röle ne yapar, nasıl çalışır? (16 Kasım 2026)

**Ne yapar:** korumanın "beyni". Hattı sürekli izler, kendi bölgesinde hata (kısa devre) olup olmadığına karar verir ve
kesiciye "aç" (trip) sinyali gönderir. Akımı röle kesmez; kesici keser.

**Zincir:** CT ve VT (büyük akımı ve gerilimi küçültüp röleye taşır) → röle (ölçer, karar verir) → trip sinyali →
kesici (hattı açar).

**İçinde:** (1) akım ve gerilimi örnekler; (2) filtreleyip 60 Hz fazörlerini çıkarır; (3) bir büyüklük hesaplar
(akımın genliği, V/I empedansı, I₂ ile V₂ arasındaki açı...); (4) bunu **ayarlarıyla** karşılaştırır; (5) koşul yeterince
uzun sürerse trip verir.

**Tipler ve ana ayarları:** aşırı akım (50/51): pickup akımı ve zaman; mesafe (21): erişim (hattın yüzde kaçı), Z = V/I;
yön (32/67): hata önde mi arkada mı; diferansiyel (87): hatta giren akım = çıkan akım mı.

**İyi rölenin dört özelliği:** seçicilik (yalnız kendi bölgesi), hız, duyarlılık (küçük hatayı da görmek), güvenlik
(hata yokken açmamak).

**Bizim konuyla bağı:** röleler jeneratörlerin hata davranışına göre tasarlanmış (büyük akım, kendiliğinden I₂).
İnverter akımı 1.2 pu ile sınırlıyor ve I₂'yi yazılımı belirliyor; bu yüzden aşırı akım ve yön elemanları şaşabiliyor.

## 69. Röle dersi 1: mini devre ve aşırı akım rölesi (51) PSCAD'de nasıl kurulur, nasıl ayarlanır? (16 Kasım 2026)

Soru 67'deki planın 1. adımı. Referans devre PSCAD'de kuruldu ve koşturuldu (`src/pscad_relay51.py`, proje
`D:\JOSHUA_TAYLOR_data\data\pscad_work\relay\r51_base.pscx`); aşağıdaki her sayı hem elle hesaplandı hem PSCAD'de
ölçüldü (`src/pscad_relay51_check.py`). Çizim: `docs/figures/relay51/r51_base_pscad.jpg`, grafik:
`docs/figures/relay51/r51_base.png`.

**Devre (tek hat gösterimi, beş parça):** kaynak 13.8 kV (arkasında 0.5 Ω reaktans) → kesici BRK → CT → hat 2 + j4 Ω →
BARA2: yük 2.4 MW ve üç fazlı hata (0.5 s'de başlıyor). 13.8 kV bir dağıtım fideri; aşırı akım rölesinin gerçekte en
çok kullanıldığı yer.

**Röle zinciri (her blok gerçek rölenin bir parçası):**

| blok (PSCAD adı) | ne yapıyor | ayarı |
|---|---|---|
| Multimeter (`multimeter`) | hattın akımını ölçüyor (Iabc, kA) | "Instantaneous Current = Yes" |
| Data tap (`datatap`) | üç fazdan A fazını seçiyor | Index 1 |
| Gain (`gain`) = ideal CT | büyük akımı rölenin seviyesine indiriyor: 200:5 | 25 (kA → sekonder A: 1000 × 5/200) |
| FFT (`fft`) | dalgadan 60 Hz bileşenin RMS genliğini çıkarıyor | 1 Phase, 60 Hz, RMS |
| Data tap | FFT'nin 7 harmoniğinden 1.sini (60 Hz) seçiyor | Index 1 |
| **51 rölesi (`itoc51`)** | akım pickup'ı geçince saymaya başlıyor, sayaç 1'e varınca trip = 1 | pickup 5 A, TD 1, IEEE "Very inverse" |
| Monostable (`monostable`) = kilit | trip bir kez 1 olunca 1'de tutuyor | 100 s |
| Kesici (`breaker3`, adı BRK) | BRK sinyali 1 olunca açıyor | — |

**Üç ayar ve nasıl seçilir:**
1. **CT oranı (200:5):** yük akımı 100 A; primer anma akımı bunun üstünde olmalı. Röle sekonder amperi görür.
2. **Pickup (5 A sekonder = 200 A primer):** rölenin "hata var" demeye başladığı akım. **Yük akımının üstünde**
   (yoksa hata yokken açar), **en küçük hata akımının altında** (yoksa hatayı görmez) olmalı. Burada yükün 2 katı.
3. **Time dial (TD) ve eğri:** ne kadar bekleyeceği. Ters zamanlı: akım büyüdükçe süre kısalır.
   IEEE C37.112 "very inverse": **t = TD × (19.61 / (M² − 1) + 0.491)**, M = akım / pickup. (Sabitler PSCAD'in
   `itoc51` kodundan okundu. Dikkat: aynı kodda "(Standard) inverse" seçeneği de bu sabitleri veriyor.)

**Elle hesap (temel durum):** faz gerilimi 13.8/√3 = 7.97 kV. Hata yolu j0.5 + 2 + j4 = 2 + j4.5 Ω, |Z| = 4.92 Ω →
hata akımı 1617 A → sekonder 40.4 A → M = 40.4/5 = 8.08 → t = 19.61/64.3 + 0.491 = **0.796 s**. Yük akımı: 98 A →
sekonder 2.45 A (pickup'ın yarısı).

**Denemeler (hesap / PSCAD):**

| deneme | röle akımı (A sekonder) | açma süresi, hesap | PSCAD |
|---|---|---|---|
| hata yok | 2.45 | açmaz | açmadı |
| üç fazlı hata, pickup 5, TD 1 | 40.4 | 0.796 s | 0.806 s |
| aynısı, **TD 0.5** | 40.4 | 0.398 s | 0.408 s |
| **hata direnci 5 Ω** (akım küçük) | 24.7 | 1.331 s | 1.344 s |
| **hata direnci 80 Ω** (akım pickup'ın altında) | 4.73 | açmaz | açmadı (2.5 s) |
| hata yok, **pickup 1 A** (yükün altında) | 2.45 | 4.43 s sonra yanlış açma | 4.48 s'de açtı |
| kilit (monostable) yok | 40.4 | — | kesici sinyali 1.2 s içinde 95 kez durum değiştirdi (aç-kapa-aç...) |

PSCAD hep ~10 ms geç: FFT'nin yeni genliği görmesi yaklaşık bir çevrim sürüyor (benim yorumum, ayrıca sınamadım).

**Öğrendiklerimiz:**
- TD süreyi doğru orantılı değiştiriyor (yarısı → yarı süre); pickup hem "görür mü"yü hem süreyi (M üzerinden) belirliyor.
- Pickup yükün altındaysa röle hata yokken açıyor (güvenlik); hata akımı pickup'ın altındaysa hiç görmüyor (duyarlılık).
- Kilit şart: kesici açınca akım sıfırlanıyor, rölenin çıkışı 21 ms sonra 0'a dönüyor, kesici hatanın üstüne geri
  kapanıyor. Gerçek rölelerde bunu trip mühürleme / kilitleme rölesi (86) yapar.
- 51'in içindeki sayaç (`IntOP`) hata boyunca 0'dan 1'e düz çıkıyor; akım kesilince yavaşça geri iniyor (eski
  disk rölelerin geri dönüşünü taklit ediyor).
- **Bizim konuyla bağı (hesap, simüle edilmedi):** bu fideri 2.4 MVA'lık bir inverter besleseydi, akımı 1.2 pu ile
  sınırlı olduğu için hata akımı en çok 1.2 × 100 = 120 A olurdu; pickup 200 A → 51 rölesi hiç açmaz. Aşırı akım
  korumasının inverterli sistemde zorlanmasının sebebi bu.

**Elle kurarken (parçaların Master Library'deki grubu, kütüphane dosyasından):** kaynak "Three Phase Voltage Source
Model 2" (Sources); kesici "3 Phase Breaker", hata "Three Phase Fault" ve "Timed Fault Logic" (Breakers Faults);
Multimeter (Meters; Components sekmesinde de var); direnç, endüktans, "Three phase resistive load" (Passive);
"Inverse Time Over Current Relay" (Protection); "On-Line Frequency Scanner" = FFT, Gain, Monostable (CSMF); Data tap ve
Data label (Miscellaneous), Output Channel (I/O Devices); bu üçü Components sekmesinin Data & I/O bölümünde de olmalı
(simgeleri var, isimlerini ekranda birlikte doğrulayacağız). Yöntem: "master" sekmesinden parçayı kopyala (Ctrl+C),
kendi sayfana yapıştır (Ctrl+V), çift tıklayıp ayarı yaz, Wire Mode ile bağla.

**Bu derste olmayanlar (sınırlar):** CT ideal (doyma yok; gerçek CT `ct_double` sonraki iş); yalnız A fazına
bakılıyor (gerçek rölede üç faz + toprak elemanı 51N); yalnız üç fazlı hata; tek röle (başka röleyle zaman
koordinasyonu yok); anlık eleman (50) yok. Sıradaki: 2. adım, aynı devrede mesafe rölesi (mho).

## 70. Hangi rölede, hangi devrede çalışacağız, amacımız ne? (16 Kasım 2026)

**Amaç (hocanın 3 Kasım isteği):** rölenin ne olduğunu, tiplerini ve **ayarlarını** kendimiz anlatabilmek ve PSCAD'de
kendimiz ayarlayabilmek; sonra bize hangi röle tipinin uygun olduğuna karar vermek.

**Hangi röleler (sırayla, üç tane):**

| sıra | röle | neye bakar | ana ayarı | durum |
|---|---|---|---|---|
| 1 | aşırı akım (51) | akımın büyüklüğü | pickup, time dial | referans kuruldu (soru 69), elle kurulacak |
| 2 | mesafe (21, mho) | V/I = empedans, hata ne kadar uzakta | erişim (hattın yüzde kaçı) | sırada |
| 3 | **negatif-bileşen yön (32Q, `dir_neg32`)** | hata önde mi arkada mı | Z2F, Z2R, a2, k2 | sırada; **bizim asıl rölemiz** |

1 ve 2 öğrenmek için (en basit ve en yaygın iki tip); 3 projenin kendisi: NREL raporunun baktığı ve bizim Python'da
modellediğimiz eleman.

**Hangi devre:**
- **Şimdi: mini devre** (soru 69): tek kaynak, tek hat, yük, hata. Üç röle de bunun üstünde, küçük eklemelerle:
  mesafe ve yön için gerilim ölçümü (VT); yön için hattın öbür ucuna ikinci bir kaynak (tek kaynakta hata hep
  "önde" olur, yönün anlamı kalmaz). Bu iki ekleme benim planım, henüz kurulmadı.
- **Sonra: KIUC iki baralı devre** (NREL raporu, 57.1 kV, inverterli): PSCAD'in kendi `dir_neg32` elemanını koyup
  bizim Python 32Q modelimizle aynı kararı verip vermediğine bakmak (soru 62'deki açık).

**En son hedef:** inverterli sistemde hangi röle elemanının neden şaştığını gerçek röle bloğuyla göstermek ve hocanın
sinyalinin (δ) buna yardım edip etmediğini aynı blokla sınamak. Çok inverterli / grid-forming işler bu bitene kadar
bekliyor.

## 71. Hangi tip röleler var, şebekenin neresinde kullanılır, terimler ne demek? (16 Kasım 2026)

Genel ders kitabı bilgisi (kaynak gösterilerek doğrulanmadı; hocaya sunmadan önce bir koruma kitabıyla, örn.
Blackburn & Domin ya da IEEE C37.2, karşılaştırılmalı).

**Temel fikir:** şebeke **koruma bölgelerine** ayrılır (her jeneratör, trafo, bara, hat ayrı bölge). Her bölgenin
kendi rölesi ve kesicileri vardır; hata olunca yalnız o bölge kesilir. Her röle tipi **tek bir soru** sorar.

**Numaralar:** röle tiplerinin dünyaca kullanılan kısa adları (ANSI / IEEE C37.2 cihaz numaraları).

| no | adı | sorduğu soru | en çok nerede | ana ayarı |
|---|---|---|---|---|
| 50 | anlık aşırı akım | akım çok mu büyük? (beklemeden açar) | dağıtım fideri | pickup |
| 51 | zamanlı aşırı akım | akım büyük mü, ne kadar süredir? | dağıtım fideri; her yerde yedek | pickup, time dial |
| 67 | yönlü aşırı akım | akım büyük mü **ve** hata önümde mi? | iki taraftan beslenen hatlar | pickup + yön |
| 21 | mesafe | V/I'ya göre hata ne kadar uzakta? | iletim hatları | erişim (hattın yüzdesi) |
| 87 | diferansiyel | giren akım = çıkan akım mı? | jeneratör, trafo, bara, kısa hat | fark eşiği, eğim |
| 27 / 59 | düşük / yüksek gerilim | gerilim sınırların dışında mı? | jeneratör, inverter bağlantısı | gerilim eşiği, süre |
| 81 | frekans | frekans sınırların dışında mı? | jeneratör, inverter, yük atma | frekans eşiği, süre |
| 79 | tekrar kapama | hata geçici miydi? (kesiciyi geri kapatır) | havai dağıtım ve iletim hatları | deneme sayısı, bekleme |
| 86 | kilitleme | (trip'i tutar, elle sıfırlanır) | her yerde | — |
| 52 | kesici | (röle değil; akımı kesen cihaz) | her yerde | — |

Sonuna eklenen harfler: **N** ya da **G** = toprak (51N: toprak aşırı akımı), **Q** = negatif bileşen. **32Q**, SEL
rölelerinde negatif-bileşen **yön elemanının** adı; tek başına açmaz, 67 ve 21'e "hata önde / arkada" bilgisini verir.
(ANSI'de 32 aslında "yönlü güç" rölesidir; SEL yön elemanlarını 32 ile adlandırıyor.)

**Neden farklı yerde farklı röle:**
- **Dağıtım fideri** tek taraftan beslenir, akım hep aynı yöne akar → en basit röle yeter: aşırı akım (50/51).
- **İletim hattı** iki taraftan beslenir, hata akımı kaynağa göre değişir → akımın büyüklüğü yetmez; mesafe (21) ve
  yön (67/32Q) gerekir; önemli hatlarda hat diferansiyeli (87L).
- **Jeneratör, trafo, bara** küçük ve iki ucu aynı yerde → giren ve çıkan akımı karşılaştırmak kolay: diferansiyel (87).
- **Ana ve yedek koruma:** her bölgenin bir ana rölesi olur; o çalışmazsa daha yavaş ayarlanmış bir yedek (çoğunlukla
  51 ya da komşu hattın mesafe rölesi) açar.

**Terimler:**
- **Hata (fault):** kısa devre; iletkenin toprağa ya da başka faza değmesi.
- **CT / VT (PT):** akım ve gerilim trafosu; büyük akımı ve gerilimi rölenin ölçebileceği seviyeye indirir (200:5 gibi).
- **Primer / sekonder:** CT'nin hat tarafı / röle tarafı. Röle ayarları sekonder amper ile yazılır.
- **Pickup:** rölenin "hata var" demeye başladığı eşik.
- **Time dial (TD):** ters zamanlı rölede bekleme süresini ölçekleyen ayar.
- **Trip:** rölenin kesiciye gönderdiği "aç" sinyali.
- **Erişim (reach):** mesafe rölesinin hattın ne kadarını koruduğu (örn. %80).
- **Koordinasyon:** hataya en yakın rölenin önce, uzaktakinin sonra açması için sürelerin sıralanması.
- **Fazör:** 60 Hz dalganın genliği ve açısı; röle hesaplarını bununla yapar.
- **Pozitif / negatif / sıfır bileşen (I1, I2, I0):** üç faz akımının üç parçası. I1 dengeli normal kısım; I2 ve I0
  yalnız dengesizlikte (çoğu hatada) ortaya çıkar; yön elemanı bu yüzden I2'ye bakar.

**Bizim yerimiz:** inverterli bir kaynağa bağlı **hat** koruması; yani tablodaki 21, 67 ve 32Q. İnverter akımı
sınırladığı ve I2'yi yazılımı belirlediği için en çok etkilenenler 50/51 (akım küçük kalır) ve 32Q (I2 bastırılırsa
karar veremez). Ders sırası (51 → 21 → 32Q) bu yüzden.

## 72. Gerçek bir tesis çiziminde röleler nasıl gösteriliyor? (16 Kasım 2026, örnek fotoğraf)

Kullanıcının gösterdiği bir tek hat şemasının "Relay information" bölümü (fotoğraf depoya **eklenmedi**: depo açık,
çizim bir tesise ait olabilir). Fotoğraf eğik; numaralar benim okumam, birkaçı yanlış okunmuş olabilir. Numaraların
anlamları genel bilgi (IEEE C37.2); çizimin kendi açıklama listesi fotoğrafta kesik.

**Çizim nasıl okunur:** her kutu **bir fiziksel röle cihazı**. Üstte marka/model ve ne koruduğu; soldaki sütun
cihazın **ölçüp gösterdikleri** (A, V, W, VAr, Hz, pf); sağdaki sütun cihazda **açık olan koruma fonksiyonlarının
numaraları**; altta haberleşme (IEC 61850 + Modbus) ve sipariş kodu. Yani modern röle = tek kutu, içinde birçok
numaralı fonksiyon. Bizim "SEL-411L'in içindeki 32Q elemanı" dediğimiz de bu.

| kutu | cihaz, ne koruyor | fonksiyonlar (okunan) |
|---|---|---|
| 1, 3, 5 | ABB REF615 / REF620, fider | 50, 51, 51G, 51V, 27, 25, 64, 50BF, 74TC, 86 |
| 2 | ABB REM620, motor | 14, 26, 27, 46, 49, 66, 81U, 74TC, 86 (+ "50S") |
| 4, 9 | jeneratör koruma | 87, 40, 32, 46, 27, 59, 81O, 81U, 50, 51, 51N, 67N, 50/27, 50BF, 24, 78, 74TC, 86 |
| 6 | ABB RET620, trafo | 87, 50, 51, 51G, 64, 27, 25, 50BF, 74TC, 86 |
| 7 | ABB RED615, hat diferansiyeli | 87, 86 |
| 8 | PQM | röle değil, ölçü cihazı (V, A, W, pf, Hz, VAr) |

Soru 71 ile uyumu: fiderde aşırı akım (50/51), trafo ve jeneratörde diferansiyel (87), hepsinde kilit (86).

**Soru 71'de olmayan numaralar:** 14 düşük hız; 24 aşırı uyarma (V/Hz); 25 senkron kontrol (kesiciyi kapatmadan önce
iki taraf uyumlu mu); 26 sıcaklık; 32 yönlü güç (jeneratörde ters güç); 40 uyarma kaybı; 46 negatif-bileşen akımı
(dengesizlik); 49 termik aşırı yük; 50BF kesici arızası (trip verildi, kesici açmadı → komşuları aç); 50/27 yanlışlıkla
enerjilendirme; 51V gerilime bağlı aşırı akım; 64 toprak hatası; 66 saatte yol alma sayısı; 67N yönlü toprak aşırı
akımı; 74TC trip devresi denetimi; 78 senkron dışı kalma; 81O / 81U yüksek / düşük frekans. VTS = gerilim trafosu
denetimi (VT sigortası atarsa gerilime bakan fonksiyonları kilitler). "50S"in anlamından emin değilim.

**Bizim için üç not:**
- Buradaki **32**, ANSI anlamıyla yönlü güç; SEL'in 32Q yön elemanıyla aynı şey değil (soru 71).
- **46** ve **67N**: negatif bileşen ve yön, gerçek cihazlarda sıradan fonksiyonlar.
- **51V** jeneratörün hata akımı zamanla düştüğü için var: gerilim düşünce pickup'ı indirir. İnverterin düşük hata
  akımı sorununa en yakın klasik çözüm (genel bilgi; bizim çalışmamızda denenmedi).

Bu bilgisayarda ABB'nin bu röleleri ayarlama programı (PCM600 2.14) kurulu görünüyor; gerçek bir rölenin ayar
listesinin nasıl göründüğüne oradan bakılabilir (açıp bakmadım).

## 73. Bizim projede dijital röle mi, eski röle tipleri mi olacak? (16 Kasım 2026)

Genel ders kitabı bilgisi (kaynakla tek tek karşılaştırılmadı).

**Cevap: dijital** (mikroişlemcili, "numerik") röle. Eski tiplerle çalışmıyoruz.

| kuşak | içinde ne var | nasıl karar verir |
|---|---|---|
| elektromekanik (eski) | bobin, dönen disk, yay | akım diski döndürür, disk kontağa değince açar |
| statik (ara dönem) | analog elektronik devre | devre akımı bir eşikle karşılaştırır |
| **dijital (bugün)** | mikroişlemci | akımı ve gerilimi örnekler, fazör hesaplar, ayarlarla karşılaştırır |

**Neden dijital:**
1. NREL raporundaki (NREL/TP-5D00-94430) röle SEL-411L; dijital bir röle.
2. Baktığımız yön elemanı (32Q) V₂ ve I₂ fazörlerinden bir sayı (z₂) hesaplıyor: dijital rölenin içindeki bir hesap
   (soru 66).
3. PSCAD'deki zincir aynı: CT/VT → FFT (fazör) → röle bloğu → trip. PSCAD rölenin kutusunu değil, içindeki hesabı
   modelliyor (soru 67, 69).
4. İnverterlerin koruma sorunu bugünün şebekesinin sorunu; orada dijital röleler var.

**Eski rölelerden kalan:** isimler ve ayarlar. 50, 51, 21, 67 numaraları, "pickup" ve "time dial" eski rölelerden
geliyor (time dial, disk rölenin üstündeki gerçek bir ayar düğmesiydi). Dijital röle aynı işleri hesapla yapıyor;
51'in ters-zaman eğrisi eski diskin davranışını taklit ediyor. 51'i öğrenmek bu yüzden boşa gitmiyor.

**Hocaya tek cümle:** "We model a digital (microprocessor) relay, like the SEL-411L in the NREL report: it samples
the CT and VT signals, computes phasors and compares them with its settings."

## 73. Çizimdeki "2500/1A" yuvarlak şey ne, neden gerekli; röledeki "VTS" ne? (16 Kasım 2026)

Soru 72'deki çizimden; genel bilgi, çizimin kendi açıklama listesiyle doğrulanmadı.

**Hattın üstündeki daire = akım trafosu (CT).** Etiketi: **2500/1A** oran (hatta 2500 A → sekonderde 1 A); yanındaki
**3** = üç tane, faz başına bir; **CLASS 1** doğruluk sınıfı (anma akımında ~%1 hata; ölçü sınıfı, PQM ölçü cihazını
beslediği için; koruma CT'leri 5P20 gibi sınıflar taşır); **5VA** anma yükü (kablo + bağlı cihaz). Hattaki üç çizgi
(///) = üç tel. İkinci daire ("1/1A ... CT to PMS") büyük olasılıkla 1:1 ara CT: aynı sinyali başka bir sisteme,
devreleri ayırarak taşır.

**CT neden gerekli (daha iyi ölçmek için değil; CT küçük bir hata ekler):**
1. Akım çok büyük: röle/ölçü cihazı 1 A ya da 5 A girişe göre yapılır; CT bilinen oranla küçültür.
2. Gerilim tehlikeli: CT ölçü devresini hattan yalıtır; röle ve panel düşük, topraklı gerilimde kalır.
3. Standart: her CT anma akımında 1 A ya da 5 A verdiği için aynı röle her hatta kullanılır.
Bedeli: gerçek CT çok büyük hata akımında doyabilir, röle akımı olduğundan küçük ve bozuk görür. Mini devremizdeki
CT ideal (kazanç bloğu), doymaz. VT aynı işi gerilim için yapar (kV → ~100 V).

**VTS = voltage transformer supervision (gerilim trafosu denetimi; "fuse failure" da denir).** Fotoğrafta "VTB" gibi
de okunuyor; yazı tipi yüzünden emin değilim, büyük olasılıkla VTS. Bir koruma değil, bir **denetim**: VT'nin
sigortası atarsa ya da kablosu koparsa röle gerilimi sıfır görür ve bunu hata sanabilir (27 düşük gerilim, 21 mesafe,
51V yanlış açar). VTS bunu ayırt eder (gerilim kayboldu ama akım normal; ya da V2 var ama I2 yok), gerilime bakan
fonksiyonları kilitler ve alarm verir. (Gerçekten "VTB" ise bara gerilim trafosu anlamına gelebilir; çizimin
açıklama listesi söyler.)

## 74. Çizimdeki Relay 6 (trafo) ve Relay 7 (hat diferansiyeli) ne yapıyor? (16 Kasım 2026)

Soru 72'deki çizimden. Fonksiyon numaraları fotoğraftan benim okumam; açıklamalar genel bilgi (ABB kılavuzlarıyla
karşılaştırılmadı, cihazların gerçek ayarları çizimde yok).

**İkisinin ortak fikri, diferansiyel (87):** korunan bölgenin iki ucuna CT konur; röle giren ve çıkan akımı
karşılaştırır. Eşitse (yük ya da dış hata) açmaz; fark varsa akım bölgenin **içinde** bir yere kaçıyordur → trip.
Yalnız kendi bölgesini görür, bu yüzden beklemeden (zaman koordinasyonu olmadan) açabilir.

**Relay 6: ABB RET620, trafo koruma rölesi.** Fonksiyonlar: 87, 50, 51, 51G, 64, 27, 25, 50BF, 74TC, 86; sol sütunda VTS.

| no | bu trafoda ne işe yarıyor |
|---|---|
| **87** (ana koruma) | trafonun iki tarafının akımını karşılaştırır; trafonun içindeki hatayı yakalar |
| 50 / 51 | yedek aşırı akım: 87 çalışmazsa ya da hata trafonun dışındaysa |
| 51G | toprak aşırı akımı (trafonun toprak bağlantısındaki akım) |
| 64 | toprak hatası; trafolarda çoğunlukla "sınırlı toprak hatası" (restricted earth fault), sargıdaki toprak hatasına duyarlı — çizimde hangisi olduğu yazmıyor |
| 27 | düşük gerilim |
| 25 | senkron kontrol: kesici kapatılmadan önce iki taraf uyumlu mu |
| 50BF | kesici arızası: trip verildi, kesici açmadı → komşu kesicileri aç |
| 74TC, 86, VTS | trip devresi denetimi, kilit, gerilim trafosu denetimi |

Trafoda 87'nin üç zorluğu ve ayarları: (1) iki taraftaki akım **farklı büyüklükte** (gerilim oranı) ve **farklı
açıda** (bağlantı grubu, örn. Dyn11) → röleye trafo oranı, bağlantı grubu ve CT oranları girilir, röle düzeltir;
(2) **enerjilendirme akımı (inrush)**: trafo devreye alınırken yalnız bir taraftan büyük akım çeker, iç hataya
benzer → röle akımdaki 2. harmoniğe bakıp o sırada kilitler; (3) CT hataları → **eğimli (bias) karakteristik**: akım
büyüdükçe trip için gereken fark da büyür. Ana ayarlar: fark pickup'ı, eğim, 2. harmonik kilitleme eşiği.

**Relay 7: ABB RED615, hat diferansiyel rölesi.** Fonksiyonlar: 87 (87L), 86.

Aynı fikir, ama bölge bir **hat ya da kablo**; iki ucu birbirinden uzak. Bu yüzden **iki röle** gerekir (her uçta
bir RED615); röleler ölçtükleri akımı bir **haberleşme kanalı** (çoğunlukla fiber optik) üzerinden birbirine yollar,
her biri kendi akımını karşı uçtan gelenle karşılaştırır; fark varsa iki uç birden açar. Bu çizimde tek kutu var;
eşi büyük olasılıkla hattın öbür ucundaki tesiste (çizimde görünmüyor). Ana ayarlar: fark pickup'ı, eğim, CT oran
düzeltmesi; haberleşme koparsa ne yapılacağı (çoğunlukla yedek aşırı akıma düşer).

**Fark özeti:** Relay 6 = 87T, tek röle, iki CT aynı trafo merkezinde, oran/açı düzeltmesi ve inrush kilidi gerekir,
yanında yedek fonksiyonlar var. Relay 7 = 87L, iki röle + haberleşme, yalnız diferansiyel.

**Bizim konuyla bağı (genel bilgi, bizim çalışmamızda denenmedi):** diferansiyel, akımın büyüklüğüne ya da yönüne değil
iki ucun farkına baktığı için inverterli sistemlerde en az etkilenen koruma olarak anılır; bedeli haberleşme kanalı.

## 75. Çizimde mesafe koruması (21) var mı? (16 Kasım 2026)

**Görünen kısımda yok.** Dokuz kutunun hiçbirinde 21 numarası okunmuyor; çizimin sağındaki açıklama listesi numara
sırasıyla gidiyor ve 14'ten sonra 24 geliyor, yani 21 listede de yok. (Relay 9 kutusunun altı ve listenin sonu
fotoğrafta kesik; 21 için bu fark etmez, çünkü liste sıralı.)

Hatlar burada aşırı akımla (50/51, fider röleleri 1, 3, 5) ve hat diferansiyeliyle (87, Relay 7) korunuyor.
Olası sebep (genel bilgi, çizimden doğrulanamaz): tesis orta gerilimli bir sanayi / üretim tesisine benziyor
(motor, jeneratör, trafo, fider); kablolar kısa. Mesafe rölesi uzun iletim hatları içindir; kısa kabloda empedans
çok küçük olduğu için "hata ne kadar uzakta" sorusu ayırt edici olmaz, onun yerine diferansiyel kullanılır.

## 76. İçinde mesafe koruması (21) olan benzer örnekleri nerede bulurum? (16 Kasım 2026)

21, iletim seviyesindeki (yaklaşık 69 kV ve üstü) hat koruma çizimlerinde görünür; soru 72'deki gibi orta gerilimli
tesis çizimlerinde çoğunlukla olmaz. Aşağıdakilerden yalnız 1. madde bu bilgisayarda dosyadan doğrulandı; diğerleri
16 Kasım 2026 web aramasının sonuçları, sayfaları açıp şekillerine bakmadım.

1. **Bu bilgisayarda, çalışan örnek:** `C:\Users\Public\Documents\PSCAD\5.0\Examples\Protection\Protection_x4.pscx`
   (PSCAD'in kendi örneği; içinde `mho_circle`, `l2l_imp`, `l2g_imp` ve `dist_relay1` modülü var). Çizim değil,
   koşan bir mesafe rölesi; 2. adımın (mho) başlangıç noktası.
2. **GE Vernova (Multilin) iletim koruma rehberi:** tipik hat paketlerini numaralarıyla listeliyor (21P, 21G, 67P,
   67N, 50BF, 25, 79). https://www.gegridsolutions.com/Multilin/family/transmission/transmission_guide.htm
3. **GE L90 kılavuzu:** hat diferansiyeli (87L) yanında 21P, 21G, 67N, 50BF, 25, 79 fonksiyon tablosu.
   https://www.manualslib.com/manual/1243803/Ge-L90.html?page=26
4. **SEL-311C (mesafe rölesi) dokümanları** ve SEL'in mesafe şemaları uygulama notu (iki uçta röle, Z1–Z4 bölgeleri).
   https://selinc.com/products/311C/docs/ , https://selinc.com/api/download/2867/?lang=en
5. **ENTSO-E, HV/EHV iletim sistemi için en iyi koruma uygulamaları** (ücretsiz PDF).
   https://eepublicdownloads.entsoe.eu/clean-documents/SOC%20documents/Best_protection_practices_for_HV_EHV_AC_transmission_system.pdf
6. **Network Protection & Automation Guide (NPAG), bölüm 10–11 (Distance protection, schemes):** ders kitabı
   düzeyinde, ayar örnekli. Resmi indirme bağlantısını doğrulayamadım; bulunan kopyaların çoğu üçüncü taraf yüklemesi.

Hocanın gönderdiği NREL raporundaki röle (SEL-411L) da bir hat rölesi ve içinde mesafe elemanları var (soru 66);
raporda bu tarz bir fonksiyon çizimi olup olmadığına yeniden bakmadım.

## 77. Mini devrede neden 13.8 kV? (17 Kasım 2026)

Benim seçimim; röle dersi için gerekli bir değer değil, herhangi bir orta gerilim olabilirdi. Neden bu:
1. **Gerçekçi:** 13.8 kV, Kuzey Amerika'da yaygın bir dağıtım (fider) gerilimi (12.47, 13.2, 13.8, 34.5 kV gibi);
   aşırı akım rölesi (51) de en çok bu seviyedeki fiderlerde kullanılıyor (soru 71). Büyük jeneratörlerin çıkış
   gerilimi de çoğunlukla 13.8 kV. (Genel bilgi.)
2. **Sayılar yuvarlak çıkıyor:** 2.4 MW yük → yaklaşık 100 A; hata → yaklaşık 1600 A. CT 200:5 ile röle 2.45 A ve
   40 A görüyor; elle hesap kolay.

Gerilim değişirse akımlar değişir, pickup ve CT oranı da ona göre seçilir; rölenin çalışma mantığı aynı kalır.

Elle kurulan devrede (`r51_hand`) kaynak 17 Kasım'da kontrol edildi: `source_3`, Inductive, 13.8 kV, 60 Hz,
L = 0.001326 H (0.5 Ω), yıldız noktası topraklı. "Base Voltage 230 kV" alanı yalnız "At the Terminal" seçilince
kullanılıyor; bizde etkisiz.

## 78. Kaynakta neden 0.5 Ω? (17 Kasım 2026)

**Ne temsil ediyor:** kaynağın arkasındaki bütün şebekeyi (trafo merkezi, üstteki iletim sistemi). Gerçek bir şebeke
sonsuz güçlü değildir; hata olunca akımı bir iç empedans sınırlar. Bu reaktans o iç empedans (Thevenin eşdeğeri).
Değer benim seçimim.

**Ne kadar güçlü bir şebeke demek:** kaynak çıkışında kısa devre olsa akım 7.97 kV / 0.5 Ω = **15.9 kA**, kısa devre
gücü 13.8² / 0.5 = **381 MVA**. Bir dağıtım trafo merkezi için makul bir değer (genel bilgi; kaynakla doğrulanmadı).

**Neden küçük:** hattın empedansından (2 + j4 Ω) küçük seçildi; böylece hata akımını çoğunlukla hat belirliyor ve
hatanın hattın neresinde olduğu akımı değiştiriyor (aşırı akım rölesinin işi bu farkı görmek).

**Değişse ne olur (BARA2'de üç fazlı hata, pickup 5 A, TD 1; elle hesap, PSCAD'de koşturulmadı):**

| kaynak reaktansı | hata akımı | röle akımı (sekonder) | M | açma süresi |
|---|---|---|---|---|
| 0 Ω (sonsuz güçlü şebeke) | 1782 A | 44.5 A | 8.91 | 0.741 s |
| **0.5 Ω (bizim)** | 1617 A | 40.4 A | 8.08 | 0.796 s |
| 5 Ω (zayıf şebeke) | 864 A | 21.6 A | 4.32 | 1.60 s |

Şebeke zayıfladıkça hata akımı küçülür, röle yavaşlar; daha da zayıflarsa pickup'ın altına düşer ve hiç görmez.
İnverterli kaynakla olan da bunun uç hali: inverter akımı ~1.2 pu ile sınırlıyor, yani çok zayıf bir kaynak gibi.

## 79. Mini devredeki aşırı akım rölesi ayarları olağan mı, gerçekte böyle mi kurulur? (17 Kasım 2026)

Genel uygulama bilgisi; bir koruma kitabı ya da kurum standardıyla karşılaştırılmadı.

**Yapı olağan, ayrıntı basitleştirilmiş.** Gerçek bir sayısal röle de aynı zinciri içinde yapar: CT akımı → örnekleme
ve filtre → 60 Hz genliği → pickup ve ters zaman eğrisiyle karşılaştırma → trip kontağı → kesicinin açma bobini.
Bizde farklı olanlar:

| bizde | gerçekte |
|---|---|
| yalnız A fazı | üç faz ayrı ayrı (en büyüğü karar verir) + toprak elemanı 51N |
| ideal CT (kazanç 25) | gerçek CT, büyük hatada doyabilir |
| PSCAD FFT bloğu | rölenin kendi filtresi (çoğunlukla bir çevrimlik Fourier) |
| monostable kilit | trip mühürleme ve kilitleme rölesi (86) |
| yalnız 51 | 51 + anlık eleman 50, çoğu fiderde tekrar kapama 79 |

**Değerler olağan aralıkta:**
- **CT 200:5:** primer anma akımı en büyük yükün biraz üstünde seçilir (yük ~100 A). 5 A sekonder Kuzey Amerika'da
  yaygın; Avrupa/IEC'de 1 A (soru 73'teki 2500/1A gibi).
- **Pickup 200 A (yükün 2 katı):** faz 51'i için yaygın kural en büyük yükün yaklaşık 1.25–2 katı; aynı zamanda en
  uzak hatanın akımının rahatça altında (bizde 1617 A, 8 kat). İki koşul da sağlanıyor.
- **Eğri, IEEE "very inverse":** fiderlerde yaygın. Eğri, aşağıdaki cihazlara (sigorta, başka röle) uyum için seçilir;
  sigortayla uyum için çoğunlukla "extremely inverse".
- **Time dial 1:** gerçekte **koordinasyonla** seçilir: alttaki cihazdan belli bir süre (çoğunlukla ~0.2–0.4 s) sonra
  açacak şekilde. Bizim devrede altta başka cihaz yok, bu yüzden TD 1 keyfi bir seçim.

**PSCAD notu:** `itoc51`'in IEEE seçeneklerinde "(Standard) inverse" ile "Very inverse" aynı sabitleri kullanıyor
(19.61, 0.491, p = 2; soru 69). IEEE C37.112'de üç eğri var (moderately, very, extremely inverse); "standard inverse"
IEC'nin adı. Biz "Very inverse"i seçtik, IEEE'nin very inverse eğrisiyle aynı.

## 80. Neden ters zamanlı (inverse time)? (17 Kasım 2026)

**Ters zamanlı:** akım ne kadar büyükse röle o kadar çabuk açar. Bizim eğri (IEEE very inverse, pickup 200 A, TD 1;
eğri formülünden hesap):

| akım / pickup (M) | hat akımı | açma süresi |
|---|---|---|
| 1.2 | 240 A | 45 s |
| 1.5 | 300 A | 16.2 s |
| 2 | 400 A | 7.03 s |
| 4 | 800 A | 1.80 s |
| 8.08 (bizim hata) | 1617 A | 0.80 s |
| 20 | 4000 A | 0.54 s |

**Neden böyle (genel bilgi):**
1. **Hasar akımla hızlı artar.** Kablo ve trafodaki ısınma akımın karesiyle orantılı (I²t). Küçük bir aşırı akıma
   cihaz bir süre dayanır; büyük hata akımına dayanmaz. Röle de buna göre bekler ya da hemen açar.
2. **Zararsız kısa aşırı akımlara izin verir.** Motor kalkışı, trafo enerjilendirme (inrush), uzun kesintiden sonra
   yüklerin hep birlikte devreye girmesi birkaç saniye pickup'ı geçebilir; sabit ve kısa bir süre bunlarda yanlış açardı.
3. **Koordinasyon.** Aynı fiderde art arda birkaç röle/sigorta varsa, hataya en yakın olan önce açmalı, kaynağa yakın
   olan yedek olarak sonra. Ters eğriler, farklı time dial'larla bu sırayı geniş bir akım aralığında korur; sigortalar
   ve cihazların hasar eğrileri de zaten ters zamanlı olduğu için onlarla uyumlu çizilebilir.

**Seçenekler:** anlık (50: hiç beklemez, çok büyük akımlar için), sabit zamanlı (akım ne olursa olsun aynı süre),
ters zamanlı (51). Fiderlerde çoğunlukla 50 + 51 birlikte kullanılır.

## 81. Elle kurulan devre (r51_hand) referansla aynı sonucu verdi mi? (17 Kasım 2026)

**Evet, birebir.** Devreyi kullanıcı PSCAD'de kendisi kurdu (`D:\JOSHUA_TAYLOR_data\data\pscad_work\relay\r51_hand.pscx`):
kaynak, kesici, CT, hat, hata + zamanlayıcı, yük; röle sırası Iabc → datatap → kazanç 25 → FFT → datatap → itoc51 →
monostable → BRK; üç çıkış kanalı. Her parça Python'dan (`mhi.pscad`, `ports()`) ve derleme mesajlarıyla kontrol edildi;
0 hata ile derlendi. Koşu 2.5 s, adım 50 µs, kayıt 250 µs.

| | elle hesap | r51_base (betikle kurulan) | **r51_hand (elle kurulan)** |
|---|---|---|---|
| röle akımı, hatadan önce | 2.44 A | 2.45 A | 2.45 A |
| röle akımı, hata sırasında | 40.42 A | 40.40 A | 40.40 A |
| açma süresi (hatadan sonra) | 0.796 s | 0.806 s | 0.806 s |
| kesici | — | 1.306 s'de açtı, açık kaldı | 1.306 s'de açtı, açık kaldı |

Grafik: `docs/figures/relay51/r51_hand.png`.

**Kurarken öğrenilenler:**
- Her parçanın bağlantı noktası belli bir yerde (ör. datatap'ta girişi sol üst uç; datalabel'da küçük daire); yazının
  durduğu yer değil.
- PSCAD, bir telin **ortasına** denk gelen girişi de bağlı sayıyor (derlemeyle doğrulandı). Benim "yalnız uçlar
  birleşince bağlanır" demem yanlıştı.
- Gerçekten bağlanmamış bir giriş derlemede "Input port ... is floating" hatası verir; en güvenilir kontrol bu.
- `itoc51`'in varsayılan eğrisi "Extremely inverse"; "Very inverse" elle seçilmeli (yoksa açma 0.56 s olurdu).

## 82. Hocaya gösterirken değerleri nereden göstereceğim ("oldu, kesici açtı" diye)? (17 Kasım 2026)

**PSCAD'in içinden, grafikle.** `r51_base`'e PSCAD'in kendi grafiği eklendi (`src/pscad_relay51.py`, devrenin altında):
üç panel, Run'a basınca canlı çizilir.

1. **Hattaki akım, A fazı (kA):** hatadan önce küçük (~0.14 kA tepe), 0.5 s'de büyür (~2.3 kA tepe), 1.31 s'de sıfır.
2. **Rölenin gördüğü akım (A, sekonder):** 2.45 A → 40.4 A → 0. Pickup 5 A.
3. **TRIP51 ve BRK:** röle 1.306 s'de 1 verir; BRK 1 olur ve öyle kalır (kesici açık).

Sağdaki okumalar iki zaman işaretinin değerlerini gösterir: **×** hata anında (0.5 s), **○** açma anında (1.306 s).
Örneğin röle akımı × 2.445 A, ○ 40.396 A; BRK × 0, ○ 1. İşaretler fareyle sürüklenebilir (PSCAD'de denenmedi).

**Sunumda sıra:** devreyi göster (her parçanın üstünde ne olduğu yazıyor) → Run → grafikte "hata 0.5 s'de başladı,
röle 40 A gördü, 0.806 s sonra trip verdi, kesici açtı ve açık kaldı" → elle hesapla karşılaştır (0.796 s).

**Dikkat:** betikle yeniden kurulunca grafiklerin dikey ölçeği −1…1'de kalıyor (API ile ayarlanamadı). Koşudan sonra
grafiğe sağ tıkla → **Zoom → Reset All Extents** (bütün grafikleri veriye sığdırır), gerekirse her panelde
**Zoom → Y Extents**. Resim: `docs/figures/relay51/r51_base_pscad_graph.jpg`.

## 83. Simülasyon her koşuda aynı hatayı alıp aynı değeri mi verir? (17 Kasım 2026)

**Evet.** PSCAD'de rastgelelik yok: aynı devre, aynı ayarlar → her koşuda birebir aynı sonuç. 17 Kasım'da `r51_base`
birkaç kez yeniden kurulup koşturuldu, elle kurulan `r51_hand` de koşturuldu; hepsinde röle akımı 40.40 A, açma
0.806 s çıktı.

Farklı sonuç için bir şeyi değiştirmek gerekir: hata direnci, hatanın yeri ya da tipi, pickup, time dial, eğri. Hatanın
başladığı an (0.5 s yerine 0.505 s gibi, dalganın başka bir noktası) ilk çevrimlerde akımı biraz değiştirir; açma
süresine etkisi küçük olmalı ama denenmedi.

Gerçek dünyada her hata farklıdır (direnç, yer, an); simülasyonun faydası da bu: bir şeyi bilerek değiştirip etkisini
tek başına görmek.

## 84. Trip verdikten sonra devre bir süre sonra kendiliğinden düzeliyor mu? (17 Kasım 2026)

**Ders devresinde (`r51_base`, `r51_hand`) hayır:** kilit (monostable) trip'i 100 s tutuyor, kesici açık kalıyor, hat
enerjisiz. Rölenin kendi çıkışı (TRIP51) 21 ms sonra 0'a dönüyor ama kesici açık kalıyor. Gerçekte bunun karşılığı
kilitleme rölesi (86): biri elle sıfırlamadan kesici kapanmaz.

**Gerçek havai hatlarda çoğunlukla evet: tekrar kapama (79).** Havai hat hatalarının çoğu geçicidir (yıldırım,
dokunup geçen dal); kesici açınca ark söner. 79 kesiciyi bir süre sonra kendisi kapatır; hata gittiyse enerji geri
gelir, hâlâ varsa röle yeniden açar ve birkaç denemeden sonra kilitlenir. (Genel bilgi.)

**Deneme (ders devresi değişmedi, iki ayrı geçici proje):** kilidin süresi 0.5 s yapıldı, yani kesici her trip'ten
0.5 s sonra kendisi kapanıyor (`src/pscad_relay51.py`'e `fdur`, `tlatch` seçenekleri eklendi; varsayılanlar 100 s,
eski davranış).

| | hata | sonuç |
|---|---|---|
| `r51_reclose_temp` | 0.5–1.5 s (geçici) | 1.306 s trip, 1.806 s geri kapama; hata gitmiş, röle akımı 2.45 A'ya döndü, enerji geri geldi |
| `r51_reclose_perm` | 0.5 s'den itibaren (kalıcı) | 1.806 s'de hatanın üstüne kapandı, **31 ms sonra** yeniden açtı; 3.5 s içinde 5 kez aç-kapa |

Kalıcı hatada ikinci açma çok hızlı: rölenin sayacı (IntOP) sıfırlanmamış (0.99'da duruyor, yavaşça iniyor), yani
röle önceki hatayı "hatırlıyor". Bizim basit modelde deneme sayısını sayan ve kilitleyen bir mantık yok, bu yüzden
sonsuza kadar aç-kapa yapıyor; gerçek 79 birkaç denemeden sonra durur. Grafik: `docs/figures/relay51/r51_reclose.png`.
Deneme projeleri PSCAD'den kapatıldı; `r51_base` ve `r51_hand` dokunulmadı.

## 85. Hocaya bu devreyi gösterince ne sormalı, hangi yöne gitmeli? (17 Kasım 2026)

3 Kasım'daki dört istek (`docs/meetings/2026-11-03_meeting.md`): (1) röle nedir, tipleri, **ayarları**; (2) içinde röle
olan küçük, basit bir devre; (3) PSCAD'de röleye ayar vermek; (4) bize hangi röle tiplerinin uygun olduğuna karar vermek.

**Gösterilecek (1–3'e cevap):** `r51_base`/`r51_hand`: 13.8 kV fider, gerçek PSCAD röle bloğu (`itoc51`), CT 200:5,
pickup 200 A, TD 1, IEEE very inverse; hata 0.5 s → trip 0.806 s (elle 0.796 s) → kesici açık kalır. Ayar
değişince sonuç değişir (TD 0.5 → 0.41 s; 5 Ω hata → 1.34 s; 80 Ω → açmaz; pickup yükün altında → yanlış açar).
Röle tipleri ve yerleri: soru 71; gerçek çizim örneği: soru 72–74.

**Sorulacaklar (4'e ve sonrasına):**
1. Bu devre istediğiniz seviyede mi, yoksa eksik gördüğünüz bir şey var mı (gerçek CT, üç faz + 51N, anlık 50)?
2. Bizim konu (inverter beslenen hat) için uygun röleler 21 (mesafe), 67/32Q (yön) ve 87L (hat diferansiyeli)
   diye düşünüyoruz. Katılıyor musunuz, önce hangisine bakalım?
3. Ayarları kendimiz ilkelerden mi seçelim (burada yaptığımız gibi), yoksa NREL raporundaki SEL ayarlarını mı alalım?
4. Bir sonraki adım aynı küçük devrede mesafe rölesi (mho) ve `dir_neg32` mi olsun, yoksa doğrudan raporun KIUC
   devresine röle bloklarını mı koyalım?
5. Python'daki 32Q modelimizi PSCAD'in `dir_neg32` bloğuyla karşılaştırmak yeterli bir doğrulama mı?
6. Üniversitede gerçek röle ya da test seti (SEL, Omicron) görebileceğimiz bir laboratuvar var mı?

**Önerilen yön (tek):** hocanın listesinde kal. Aynı küçük devrede önce mesafe (21), sonra yön (32Q, ikinci kaynak
eklenerek); sonra `dir_neg32`'yi KIUC'a koyup Python modelimizle karşılaştır. Çok inverterli / grid-forming işler
bundan sonra.

**Hocanın sorabilecekleri ve kısa cevapları:**
- Pickup neden 200 A? Yükün (98 A) ~2 katı, en uzak hatanın (1617 A) çok altında.
- TD neden 1? Koordinasyon yapılacak alt cihaz yok; keyfi seçim, gerçekte koordinasyonla seçilir.
- Neden very inverse? Fiderlerde yaygın; sigortayla uyum gerekirse extremely inverse.
- 0.8 s nereden? Eğri formülü: M = 40.4/5 = 8.08 → 0.796 s; PSCAD 0.806 s (FFT'nin bir çevrim gecikmesi).
- Yalnız A fazı mı? Evet, üç fazlı hatada yeterli; B-C hatasını görmez (sınır, bilerek).
- İnverter olsaydı? Akım ~1.2 pu ile sınırlı; 2.4 MVA inverter için ~120 A < 200 A pickup → 51 açmaz
  (elle hesap, simüle edilmedi).


## 86. Netto: "0.8 s yavaş değil mi?" Neden 0.8 s çıktı? (30 Kasım 2026)

**Haklı.** 0.8 s'yi seçmedik; **TD = 1'in sonucu**, TD = 1 de PSCAD'in `itoc51` varsayılanı (pickup 5.0 da öyle). Bir
hız hedefi ya da koordinasyon hesabı yapılmadı.
- 51 bilerek gecikmeli elemandır; hızlı açma 50'nin (anlık) işi ve devrede 50 yok.
- Aynı eğri, M = 8.08 (hesap): TD 1 → 0.796 s, 0.5 → 0.398 (PSCAD 0.408), 0.2 → 0.159, 0.1 → 0.080 s.
- TD ölçeği eğri ailesine bağlı: `itoc51`'in SEL seçeneğindeki 3.88 / 0.0963 sabitleri bizimkinin yaklaşık 1/5'i; aynı
  akımda TD 1 → 0.157 s. "TD 1" tek başına hızlı ya da yavaş demek değil.
- 50, hat sonu hatasının %125'ine (2022 A) kurulursa hattın ilk ~%78'ini görür; BARA2 hatası 51'e kalır (hesap).
- Kesici mekanizması **modellenmedi**: BRK'den 5.5 ms sonra akım sıfır (A fazı). 3-5 çevrim = 50-83 ms eklenirse temizleme
  ~0.86-0.89 s.
- ~10 ms'lik fark artık sınandı: kaydedilen Irelay eğri üzerinde integre edilince 0.8060 s (PSCAD 0.8060); yani fark
  ölçülen akımın yükselme süresi. "Bir çevrim" (16.7 ms) demek doğru değildi.
- "Zone 1" mesafe rölesi terimi; aşırı akımda en yakın karşılığı 50.

**Düzeltmeler (Claude'un hataları):**
1. Netto'ya giden mailde "a real overcurrent relay": yanlış anlaşılabilir, bu PSCAD'in röle **bloğu**; kısaltırken
   "block" kelimesi düştü.
2. Maildeki iki resim betiğin kurduğu devreden, elle kurulan `r51_hand`'den değil; devre resmi hiç koşmamış kopyadan.
3. Kesici rengi (kütüphaneden): **kırmızı = kapalı, yeşil = açık**. "Koşmadığı için kırmızı" açıklaması yanlıştı.
4. PR #72 ve commit metnindeki "all match the calculation": tekrar kapama ve kilitsiz koşular için hesap yapılmadı.
5. Soru 69'daki pickup 1 A hesabı 4.43 s değil 4.41-4.45 s; PSCAD'in 4.48 s'si t = 0'dan, kaynak yükselirken.


## 87. Son toplantının araştırma listesi: dağıtımda mesafe, röle tipleri, 51 / 67, mho / quadrilateral (30 Kasım 2026)

Metni okunan kaynaklar: **[S]** Sinclair, Finney (SEL), Martin, Sharma (Hydro One), "Distance Protection in
Distribution Systems", IEEE REPC 2013 (selinc.com/api/download/98373). **[P]** PNNL-36067, Mayıs 2024, s. 10-14.
**[C]** Calero, Guzmán, Benmouyal (SEL), "Adaptive Phase and Ground Quadrilateral Distance Elements", 2009, gözden
geçirilmiş 2017 (selinc.com/api/download/6377): yalnız giriş ve sonuç bölümleri okundu. Nikolaidis 2018 ve Basler 67
yazısı açılamadı.

**1. Dağıtımda mesafe rölesi.** Seyrek kullanılır [P s.14]: gerilim ölçümü ister (pahalı), hatlar kısa (%80 ile %120
erişim arası onlarca-yüzlerce miliohm olabilir), hata direnci daha etkili, X/R düşük olunca mho dairesi yük bölgesine
yatar. Yine de DG'li fiderlerde kullanılmış [S]: erişimi kaynağa göre değişmez, kendiliğinden yönlü. [S]'nin şeması:
hızlı 50 yerine quadrilateral (ilk sigortaya kadar empedansın %80'i), düşük ayarlı 50 yerine mho, 51 kalır ama mho
izin verince çalışır. DG röle ile hata **arasındaysa** (infeed) görünen empedans büyür, röle kısa görür.
İletimde tipik bölgeler [P s.13]: 1: %80, ek gecikme yok; 2: %120-150, örneğin 500 ms; 3: %210+, 1500 ms.

**2. Röle tipleri.** Soru 71 tablosu. Dağıtımda: 50/51 ana, 67 birden çok kaynakta, 21 DG'li/uzun fiderde, 87 iki uç +
haberleşme varsa.

**3. 51 / 67.** 51 yalnız büyüklüğe bakar; 67 gerilimi referans alıp yöne de bakar (faz için pozitif, toprak için negatif
ya da sıfır bileşen gerilimi) [P s.10]. Bizim devrenin iki kaynaklı hâlinde (iki uç eşit, 0.5 ohm) öndeki BARA2 hatası
da arkadaki hata da röleden 1618 A geçirir (hesap): 51 ayıramaz, 67 ayırır.

**4. Mho / quadrilateral.** Mho: hat açısında tek daire, ayarı erişim + açı. Quadrilateral: reaktans çizgisi (erişim) +
direnç sınırları + yön; R ve X ayrı ayarlanır. Kısa hatta quadrilateral daha çok hata direnci görür [C]; faz hatasında
mho, toprak hatasında mho + quadrilateral iletimin çoğu için yeterli bulunmuş [C].

**Bizim devrede (fazör hesabı; tek kaynak, yük ihmal, sade mho; PSCAD'de koşturulmadı).** Hat 4.472 ohm / 63.4 derece,
yük 79.4 ohm. Bölge 1 = %80 = 3.578 ohm; mho merkezi 0.8 + j1.6, yarıçap 1.789.

| hata yeri | mho'nun gördüğü en büyük Rf | aynısı 1 km hatta (0.2 + j0.4) |
|---|---|---|
| %10 | 1.93 ohm | 0.19 ohm |
| %40 | 1.79 ohm | 0.18 ohm |
| %60 | 1.20 ohm | 0.12 ohm |
| %75 | 0.41 ohm | 0.04 ohm |

%40'ta 5 ohm'luk hata: mho görmez; X 3.2, R 8 ohm quadrilateral görür (R 8 bizim seçim; [S] üst sınır olarak X'in 5
katını veriyor). Kaynak 0.5 -> 5 ohm: akım 1618 -> 864 A, empedans hep 4.472 ohm. Infeed: hattın ortasında röle akımı
kadar akım basan kaynak varsa %75'teki hata %100'de görünür.

**Netto'nun sorusuna kaynaklı cevap [S]:** TD tipik olarak en büyük hata akımında **300 ms koordinasyon payı** verecek
şekilde seçilir (modern rölede pay azaltılabilir); bizde bu hesap yok. Pickup: yükün en az 1.3 katı, Hydro One'da tipik
2 katı, hat sonu hatasının 1/2-1/3'ünden küçük -> bizim 200 A uygun (98 A, 1618 A). 50: yükün 4-6 katı, bara hatasının
yarısından küçük.

**PSCAD parçaları:** l2l_imp / l2g_imp (empedans), mho_circle, trip_polygon (quadrilateral), dir_neg32. Hazır bir faz
yön (67) bloğu Protection grubunda görünmüyor. Önerilen sıra: (A) mho, (B) quadrilateral, Rf 0 / 1 / 5 ohm ile
karşılaştır, (C) ikinci kaynak: 51 / 67, (D) infeed. Dorukhan'ın 6. (yön) ve 7. (mesafe) dersleri aynı konular.

## 88. Kaç zone olur? Bara sayısına göre mi değişir? (30 Kasım 2026)

**Hayır, bara sayısına göre değişmez.** Zone sayısı rölenin bir ayarıdır. Yaygın kullanım ileri yönde **3 zone**,
bazen bir de geriye bakan zone. Her zone iki şeyden oluşur: **ne kadar uzağa baktığı (reach)** ve **ne kadar
beklediği (gecikme)**.

| Zone | Nereye kadar bakar | Gecikme | Neden |
|---|---|---|---|
| Zone 1 | korunan hattın ~%80'i | yok (anında) | hat sonunu kesin görmemek için %20 pay (ölçüm hatası, CT/VT) |
| Zone 2 | hattın %120–150'si | ~0.3–0.5 s | Zone 1'in bıraktığı son %20'yi kapatır, bir sonraki hattın başına taşar |
| Zone 3 | sonraki hattın da sonuna kadar (+%20) | ~1 s ve üstü | yedek: komşu hattın rölesi açmazsa |

Zone'ların uzunluğu **hatta göre** ayarlanır (hattın empedansının yüzdesi). Bara sayısı sadece Zone 2 ve Zone 3'ün
nereye taşacağını belirler.

**Bizim devrede:** tek hat var (kaynak → BARA2), BARA2'nin ötesinde başka hat yok. Bu yüzden anlamlı olanlar
Zone 1 (%80 = 3.58 ohm) ve Zone 2 (%120–150). Zone 3'ün koruyacağı bir "sonraki hat" yok. Önce Zone 1'i
kuruyoruz: %40'taki hatayı anında açmalı, BARA2'deki hatayı (%100) açmamalı. O hatayı Zone 2 (gecikmeli) ya da
şimdilik 51 rölesi açar.

**Dağıtımda:** hatlar kısa ve radyal (tek yönden beslenir), sık sık 2–3 zone kullanılır. Zone 3 uzun olunca yük
akımını hata sanabilir (load encroachment, Soru-Cevap 87).

## 89. Zone 1 9.5 ms'de açtı. Yarım çevrim değil mi, FFT bir çevrim beklemiyor mu? (1 Aralık 2026)

**Evet, 9.5 ms yarım çevrimden biraz fazla** (bir çevrim 1/60 s = 16.7 ms, 9.5 / 16.7 = 0.57 çevrim). FFT bir
çevrimlik pencereye bakar, ama rölenin açması için Z'nin **oturmasını** beklemesi gerekmez. Z dairenin **içine
girdiği an** açar.

**Neden bu kadar erken giriyor?** Hata anında pencerenin bir kısmı hâlâ hata öncesi (yük akımı ~98 A), bir kısmı
hata (~3500 A). Hata akımı yük akımının ~35 katı olduğu için pencereye birkaç ms'lik hata girince akım fazörü
hata akımına yaklaşır. Voltaj da düşer. Z = V / I yük noktasından (81 + j4 ohm) hata noktasına (0.8 + j1.6 ohm)
doğru yol alır (r21_base, 0.25 ms adımla):

| t [s] | R [ohm] | X [ohm] | dairenin içinde mi |
|---|---|---|---|
| 0.5000 | 81.3 | 4.0 | hayır (hata öncesi) |
| 0.5045 | 11.5 | -2.8 | hayır (geçiş, salınıyor) |
| 0.5090 | 2.64 | 2.04 | hayır |
| 0.5105 | 1.83 | 2.31 | **evet** → TRIP21 0.5095 s |
| ~0.525 | 0.69–0.81 | 1.5–1.6 | evet, oturuyor (bir çevrim sonra) |

Yani röle **geçiş sırasında**, Z daha oturmadan açtı. %40 hatası dairenin tam ortasında olduğu için yol daireye
erken giriyor. Hata Zone 1 sınırına (%80) yakın olsaydı, Z ancak oturunca, yani yaklaşık bir çevrim sonra girerdi.

**Bunun riski:** geçişteki salınım hat sonundaki bir hatayı da bir anlığına dairenin içine sokabilir (overreach).
BARA2 denemesinde bu olmadı: en yakın geçiş merkeze 2.24 ohm, yarıçap 1.79 ohm. Gerçek röleler bunu güvenlik
sayacıyla önler: Z dairenin içinde **birkaç örnek üst üste** kalmalı. PSCAD'in mho_circle bloğunda böyle bir sayaç
yok, örnek anında açıyor.

**Düzeltme (benim söylediğim):** "9.5 ms Netto'nun beklediği hız" dedim. Bu karışık bir ifadeydi. Netto'nun
3–5 çevrimi **kesicinin** açma süresi. 9.5 ms ise sadece rölenin karar süresi. Modelde kesici anında açıyor. Gerçekte
toplam süre ≈ röle (yarım–bir çevrim) + kesici (3–5 çevrim) ≈ 60–100 ms olur. Yine de 51'in 800 ms'sinden çok hızlı.

## 90. Parça 2'deki her parça ne işe yarıyor? (FFT, Mag, Ph, datatap, etiketler) (1 Aralık 2026)

**Amaç:** mesafe rölesi Z = V / I bulmak istiyor. Z kompleks: |Z| = |V| / |I| ve açı(Z) = açı(V) − açı(I). Yani hem
V'nin hem I'nın **büyüklüğü ve açısı** lazım. Örnek, %40 hatası: |V| = 6.36 kV, |I| = 3.55 kA → |Z| = 1.79 ohm; V ile I
arasında 63° → Z = 0.81 + j1.6 ohm.

| Parça | Ne yapıyor | Neden |
|---|---|---|
| `Vabc`, `Iabc` etiketleri | multimetrenin ölçtüğünü FFT'ye getirir | aynı isim = bağlı, uzun tel yok |
| FFT | salınan dalgayı iki sayıya çevirir: büyüklük ve açı | dalga dalgaya bölünmez, sayı sayıya bölünür |
| 3 Phase SLD | tek kablodaki üç fazı A, B, C diye ayırır | Mag1 / Ph1 = A, Mag2 / Ph2 = B, Mag3 / Ph3 = C |
| Mag (üstte) | fazın büyüklüğü, RMS (kV, kA) | \|V\| / \|I\| |
| Ph (sağda) | fazın açısı, radyan | açı(V) − açı(I) |
| "(7)" | her çıkışta 7 sayı: 60, 120 … 420 Hz | bize yalnız 60 Hz lazım |
| datatap, Index 1 | 7 sayıdan 1.'yi (60 Hz) seçer | ders 1'deki 51'de de aynısı |
| `VA_m`, `IA_p` … | seçilen sayıya isim verir | Parça 3'te empedans bloğu isimle alır |

**Neden sadece A ve B?** Empedans bloğu (l2l_imp) Z = (Va − Vb) / (Ia − Ib) hesaplar (AB döngüsü). Fazlar arası
hatalarda (üç fazlı dahil) bu hattın kendi empedansını verir. Gerçek röleler AB, BC, CA için üçünü de hesaplar.
Toplam 8 sayı (4 büyüklük + 4 açı) → l2l_imp → R ve X → mho dairesi.

## 91. Neden iki faza (A ve B) bakıyoruz? (1 Aralık 2026)

Hata akımı bir **döngü** üzerinden akar, röle o döngünün empedansını ölçmeli. AB hatasında akım A'dan gider, B'den
döner: döngünün voltajı Va − Vb, akımı Ia − Ib = 2I. Bölünce Z = (Va − Vb) / (Ia − Ib) = uzaklık × hattın ohm'u.
Sadece Va / Ia dönüş yolunu (B) saymaz, yanlış çıkar.

| Hata tipi | Dönüş yolu | Formül | PSCAD bloğu |
|---|---|---|---|
| faz–faz (AB, BC, CA) | diğer faz | (Va − Vb) / (Ia − Ib) | l2l_imp |
| faz–toprak (AG …) | toprak | Va / (Ia + k0·I0) | l2g_imp |
| üç fazlı (bizimki) | dengeli | ikisi de doğru | ikisi de |

Biz AB'yi seçtik: hatamız üç fazlı (her döngü aynı Z'yi verir) ve AB hem üç fazlı hem faz–faz hatada doğru; k0 ile
şimdilik uğraşmıyoruz. Gerçek röle hata tipini bilmediği için 6 döngüyü (AB, BC, CA, AG, BG, CG) aynı anda hesaplar.

## 92. Elle kurulan mesafe rölesinin (r21_hand) grafiği nasıl okunur? (1 Aralık 2026)

Resim: `docs/figures/relay21/r21_hand_40.png` (hata hattın %40'ında, 0.5 s). r21_hand sonucu r21_base ile aynı:
hata öncesi Z = 81.30 + j4.00 ohm, TRIP21 = BRK 0.5095 s, TRIP51 yok.

**Sol üst (empedans, 0–0.7 s):** 0–0.1 s empedans bloğunun başlangıç değerleri (R 100, X 0; FFT dolmadan
anlamsız sayı vermesin). 0.1–0.5 s R ≈ 81.3, X ≈ 4.0: hat + yük (2 + 79.35 + j4), yük akımı küçük olduğu için V/I
büyük. 0.5 s'de hata: ikisi de sıfıra yakın düşer. 0.53–0.55 s sivri sıçramalar: kesici açık, akım sıfıra iniyor,
V/I anlamsız (gerçek değil).

**Sol alt (490–530 ms):** 501–506 ms geçiş, FFT penceresi yarı eski yarı yeni, X bir an eksiye iniyor. 509.5 ms'de
R ≈ 2.2, X ≈ 2.3 → dairenin içinde → TRIP21. Sonra kesici açık olduğu için değer 0.81 + j1.6'da oturamıyor.

**Sağ üst (R-X düzlemi):** daire = Zone 1. Kesikli çizgi = hat (0 → 2 + j4); hattaki her hata bu çizginin üstüne
düşer, dairenin çapı çizginin %80'lik parçası. Turuncu = Z'nin 500–512 ms yolu, sağdan (81 + j4) gelip daireye girer.
Yeşil = %40 hatasının oturduğu yer (0.81 + j1.6, Zone 1 kapalı koşudan, r21_40_noz1). Mor = BARA2 hatası
(2.01 + j4), dairenin dışında → Zone 1 açmamalı.

## 93. Mesafe rölesi grafiğini hocaya nasıl anlatırım? (1 Aralık 2026)

Sıra: devre → ayar → grafik (önce R-X düzlemi) → elle hesap → sınırlar. İngilizce konuşma metni:

1. **Circuit:** "We added a distance relay, zone 1 mho, to the same 13.8 kV feeder from the overcurrent lesson. The
   line is split 40 % / 60 % so we can fault inside zone 1 and at the line end. Vabc and Iabc go through an FFT to
   phasors, the impedance block computes Z = (Va − Vb) / (Ia − Ib), the mho block trips if Z is inside the circle.
   51 and 21 trips go through an OR gate to the breaker."
2. **Setting:** "Zone 1 reaches 80 % of the line, 0.8 × (2 + j4) = 1.6 + j3.2 ohm; that is the circle's diameter, so
   the centre is 0.8 + j1.6 and the radius 1.789 ohm."
3. **R-X plane:** "The dashed line is the line impedance. Before the fault the relay sees the load, about 81 + j4 ohm.
   At 0.5 s Z moves left and enters the circle; it settles at 0.81 + j1.6 ohm, 40 % of the line plus the 0.01 ohm
   fault. The end-of-line fault, 2 + j4, is outside zone 1." **Time:** "TRIP21 at 509.5 ms, 9.5 ms after the fault."
4. **Check:** "PSCAD matches the hand calculation: 81.30 + j4.00 before, 0.81 + j1.60 during the fault."
5. **Limits (söyle, sorulmadan):** trip came during the transient, before the phasor settled, and the PSCAD mho block
   has no security counter; breaker time not modelled (add 3–5 cycles); ideal CT/VT, primary ohms.

Olası sorular: "Why only AB?" → three-phase fault, all loops see the same Z; a real relay computes six loops.
"End-of-line fault?" → BARA2 denemesi: zone 1 açmadı, 51 0.806 s'de açtı (zone 2'nin işi). "Next?" → quadrilateral,
Rf 0 / 1 / 5 ohm karşılaştırması. Toplantıdan önce BARA2 denemesini de koş: "içeride açtı, dışarıda açmadı".

## 94. Grafiğin en basit anlatımı (1 Aralık 2026)

PSCAD grafiği 0–2.5 s ve ±200 ohm gösterirken hiçbir şey görünmüyordu (her şey 0.5 s'de birkaç ms'de oluyor, kesici
açıldıktan sonraki anlamsız iğneler ölçeği bozuyor). Grafik 0.45–0.6 s'ye yakınlaştırıldı (r21_hand).

**Üst grafik = uzaklık göstergesi.** Büyük sayı: yakında sorun yok; küçük sayı: çok yakında arıza. 0.5 s'den önce
R21 ≈ 81 ohm (normal, akım yüke gidiyor). 0.5 s'de hata: birkaç ms'de 81'den ~0'a iner. 0.53 s sonrası iğneler:
kesici açık, akım yok, anlamsız.

**Alt grafik = röle ne yaptı.** BRK 0.51 s'de 1 (hatadan 10 ms sonra kesici açıldı). TRIP21 aynı anda 1 (açan
mesafe rölesi). TRIP51 hep 0 (51'e iş kalmadı). TRIP21 0.53 s'de 0'a döner ama BRK 1'de kalır: mandal (latch)
tutuyor.

Tek cümle: hata olunca röle "çok yakında arıza" gördü (81 → ~0) ve 10 ms'de kesiciyi açtı.
