import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button
import skfuzzy as fuzz
from skfuzzy import control as ctrl

# =========================================================
# Fiziksel parametreler
# =========================================================
yercekimi = 9.81            # Yerçekimi ivmesi (m/s^2)
dt = 0.02                  # Zaman adımı (s)
top_yaricap = 0.05         # Top yarıçapı (m)
cubuk_yarim_uzunluk = 1.0  # Çubuğun yarı uzunluğu (m)

# =========================================================
# Sistem durum değişkenleri
# =========================================================
top_konum = 0.2            # Topun çubuk üzerindeki konumu
top_hiz = 0.0              # Topun hızı

cubuk_aci_gercek = 0.0     # Motorun ürettiği gerçek çubuk açısı
cubuk_aci_dinamik = 0.0    # Dinamik hesaplamada kullanılan açı
cubuk_aci_gorsel = 0.0     # Görselleştirmede kullanılan açı

zaman = 0.0

# =========================================================
# Performans metrikleri
# =========================================================
konum_gecmisi = []
hiz_gecmisi = []
aci_gecmisi = []
zaman_gecmisi = []

# =========================================================
# Gürültü ve bozucular
# =========================================================
olcum_gurultusu_acik = False
fiziksel_gurultu_acik = False
cubuk_darbesi = 0.0

# =========================================================
# Kontrolör seçimi
# =========================================================
kontrolor_tipi = 'sezgisel'  # 'sezgisel' veya 'otomatik'

# =========================================================
# Sezgisel Bulanık Kontrolör
# =========================================================
def sezgisel_bulanik_kontrolor_olustur():
    # Girdi değişkenleri
    konum = ctrl.Antecedent(np.arange(-1.0, 1.01, 0.01), 'konum')
    hiz = ctrl.Antecedent(np.arange(-2.0, 2.01, 0.01), 'hiz')
    
    # Çıktı değişkeni
    aci = ctrl.Consequent(np.arange(-0.5, 0.51, 0.01), 'aci')
    
    # Konum üyelik fonksiyonları
    konum['NB'] = fuzz.trimf(konum.universe, [-1.0, -0.8, -0.4])
    konum['NS'] = fuzz.trimf(konum.universe, [-0.6, -0.3, 0.0])
    konum['Z'] = fuzz.trimf(konum.universe, [-0.2, 0.0, 0.2])
    konum['PS'] = fuzz.trimf(konum.universe, [0.0, 0.3, 0.6])
    konum['PB'] = fuzz.trimf(konum.universe, [0.4, 0.8, 1.0])
    
    # Hız üyelik fonksiyonları
    hiz['N'] = fuzz.trimf(hiz.universe, [-2.0, -1.0, 0.0])
    hiz['Z'] = fuzz.trimf(hiz.universe, [-0.5, 0.0, 0.5])
    hiz['P'] = fuzz.trimf(hiz.universe, [0.0, 1.0, 2.0])
    
    # Çıktı üyelik fonksiyonları
    aci['NB'] = fuzz.trimf(aci.universe, [-0.5, -0.4, -0.2])
    aci['NS'] = fuzz.trimf(aci.universe, [-0.3, -0.15, 0.0])
    aci['Z'] = fuzz.trimf(aci.universe, [-0.1, 0.0, 0.1])
    aci['PS'] = fuzz.trimf(aci.universe, [0.0, 0.15, 0.3])
    aci['PB'] = fuzz.trimf(aci.universe, [0.2, 0.4, 0.5])
    
    # Kurallar
    kurallar = [
        ctrl.Rule(konum['NB'] & hiz['N'], aci['PB']),
        ctrl.Rule(konum['NB'] & hiz['Z'], aci['PB']),
        ctrl.Rule(konum['NB'] & hiz['P'], aci['PS']),
        
        ctrl.Rule(konum['NS'] & hiz['N'], aci['PB']),
        ctrl.Rule(konum['NS'] & hiz['Z'], aci['PS']),
        ctrl.Rule(konum['NS'] & hiz['P'], aci['Z']),
        
        ctrl.Rule(konum['Z'] & hiz['N'], aci['PS']),
        ctrl.Rule(konum['Z'] & hiz['Z'], aci['Z']),
        ctrl.Rule(konum['Z'] & hiz['P'], aci['NS']),
        
        ctrl.Rule(konum['PS'] & hiz['N'], aci['Z']),
        ctrl.Rule(konum['PS'] & hiz['Z'], aci['NS']),
        ctrl.Rule(konum['PS'] & hiz['P'], aci['NB']),
        
        ctrl.Rule(konum['PB'] & hiz['N'], aci['NS']),
        ctrl.Rule(konum['PB'] & hiz['Z'], aci['NB']),
        ctrl.Rule(konum['PB'] & hiz['P'], aci['NB']),
    ]
    
    kontrol_sistemi = ctrl.ControlSystem(kurallar)
    kontrolor = ctrl.ControlSystemSimulation(kontrol_sistemi)
    return kontrolor

sezgisel_kontrolor = sezgisel_bulanik_kontrolor_olustur()
sezgisel_konum = ctrl.Antecedent(np.arange(-1.0, 1.01, 0.01), 'konum')
sezgisel_hiz = ctrl.Antecedent(np.arange(-2.0, 2.01, 0.01), 'hiz')
sezgisel_aci = ctrl.Consequent(np.arange(-0.5, 0.51, 0.01), 'aci')
sezgisel_konum['NB'] = fuzz.trimf(sezgisel_konum.universe, [-1.0, -0.8, -0.4])
sezgisel_konum['NS'] = fuzz.trimf(sezgisel_konum.universe, [-0.6, -0.3, 0.0])
sezgisel_konum['Z'] = fuzz.trimf(sezgisel_konum.universe, [-0.2, 0.0, 0.2])
sezgisel_konum['PS'] = fuzz.trimf(sezgisel_konum.universe, [0.0, 0.3, 0.6])
sezgisel_konum['PB'] = fuzz.trimf(sezgisel_konum.universe, [0.4, 0.8, 1.0])
sezgisel_hiz['N'] = fuzz.trimf(sezgisel_hiz.universe, [-2.0, -1.0, 0.0])
sezgisel_hiz['Z'] = fuzz.trimf(sezgisel_hiz.universe, [-0.5, 0.0, 0.5])
sezgisel_hiz['P'] = fuzz.trimf(sezgisel_hiz.universe, [0.0, 1.0, 2.0])
sezgisel_aci['NB'] = fuzz.trimf(sezgisel_aci.universe, [-0.5, -0.4, -0.2])
sezgisel_aci['NS'] = fuzz.trimf(sezgisel_aci.universe, [-0.3, -0.15, 0.0])
sezgisel_aci['Z'] = fuzz.trimf(sezgisel_aci.universe, [-0.1, 0.0, 0.1])
sezgisel_aci['PS'] = fuzz.trimf(sezgisel_aci.universe, [0.0, 0.15, 0.3])
sezgisel_aci['PB'] = fuzz.trimf(sezgisel_aci.universe, [0.2, 0.4, 0.5])

# =========================================================
# Otomatik Bulanık Kontrolör (Adaptif)
# =========================================================
def otomatik_bulanik_kontrolor_olustur():
    # Girdi değişkenleri
    konum = ctrl.Antecedent(np.arange(-1.0, 1.01, 0.01), 'konum')
    hiz = ctrl.Antecedent(np.arange(-2.0, 2.01, 0.01), 'hiz')
    
    # Çıktı değişkeni
    aci = ctrl.Consequent(np.arange(-0.5, 0.51, 0.01), 'aci')
    
    # Daha yumuşak geçişli üyelik fonksiyonları (Gaussian benzeri)
    konum['NB'] = fuzz.gaussmf(konum.universe, -0.7, 0.2)
    konum['NS'] = fuzz.gaussmf(konum.universe, -0.3, 0.15)
    konum['Z'] = fuzz.gaussmf(konum.universe, 0.0, 0.15)
    konum['PS'] = fuzz.gaussmf(konum.universe, 0.3, 0.15)
    konum['PB'] = fuzz.gaussmf(konum.universe, 0.7, 0.2)
    
    hiz['N'] = fuzz.gaussmf(hiz.universe, -0.8, 0.4)
    hiz['Z'] = fuzz.gaussmf(hiz.universe, 0.0, 0.3)
    hiz['P'] = fuzz.gaussmf(hiz.universe, 0.8, 0.4)
    
    aci['NB'] = fuzz.gaussmf(aci.universe, -0.3, 0.1)
    aci['NS'] = fuzz.gaussmf(aci.universe, -0.15, 0.08)
    aci['Z'] = fuzz.gaussmf(aci.universe, 0.0, 0.08)
    aci['PS'] = fuzz.gaussmf(aci.universe, 0.15, 0.08)
    aci['PB'] = fuzz.gaussmf(aci.universe, 0.3, 0.1)
    
    # Otomatik sistem için daha fazla kural (25 kural)
    kurallar = []
    konum_etiketleri = ['NB', 'NS', 'Z', 'PS', 'PB']
    hiz_etiketleri = ['N', 'Z', 'P']
    aci_etiketleri = ['NB', 'NS', 'Z', 'PS', 'PB']
    
    # Otomatik kural oluşturma: konum ve hız kombinasyonlarına göre
    kural_matrisi = [
        ['PB', 'PB', 'PS'],
        ['PB', 'PS', 'Z'],
        ['PS', 'Z', 'NS'],
        ['Z', 'NS', 'NB'],
        ['NS', 'NB', 'NB']
    ]
    
    for i, konum_etiket in enumerate(konum_etiketleri):
        for j, hiz_etiket in enumerate(hiz_etiketleri):
            aci_etiket = kural_matrisi[i][j]
            kurallar.append(ctrl.Rule(konum[konum_etiket] & hiz[hiz_etiket], aci[aci_etiket]))
    
    kontrol_sistemi = ctrl.ControlSystem(kurallar)
    kontrolor = ctrl.ControlSystemSimulation(kontrol_sistemi)
    return kontrolor

otomatik_kontrolor = otomatik_bulanik_kontrolor_olustur()
otomatik_konum = ctrl.Antecedent(np.arange(-1.0, 1.01, 0.01), 'konum')
otomatik_hiz = ctrl.Antecedent(np.arange(-2.0, 2.01, 0.01), 'hiz')
otomatik_aci = ctrl.Consequent(np.arange(-0.5, 0.51, 0.01), 'aci')
otomatik_konum['NB'] = fuzz.gaussmf(otomatik_konum.universe, -0.7, 0.2)
otomatik_konum['NS'] = fuzz.gaussmf(otomatik_konum.universe, -0.3, 0.15)
otomatik_konum['Z'] = fuzz.gaussmf(otomatik_konum.universe, 0.0, 0.15)
otomatik_konum['PS'] = fuzz.gaussmf(otomatik_konum.universe, 0.3, 0.15)
otomatik_konum['PB'] = fuzz.gaussmf(otomatik_konum.universe, 0.7, 0.2)
otomatik_hiz['N'] = fuzz.gaussmf(otomatik_hiz.universe, -0.8, 0.4)
otomatik_hiz['Z'] = fuzz.gaussmf(otomatik_hiz.universe, 0.0, 0.3)
otomatik_hiz['P'] = fuzz.gaussmf(otomatik_hiz.universe, 0.8, 0.4)
otomatik_aci['NB'] = fuzz.gaussmf(otomatik_aci.universe, -0.3, 0.1)
otomatik_aci['NS'] = fuzz.gaussmf(otomatik_aci.universe, -0.15, 0.08)
otomatik_aci['Z'] = fuzz.gaussmf(otomatik_aci.universe, 0.0, 0.08)
otomatik_aci['PS'] = fuzz.gaussmf(otomatik_aci.universe, 0.15, 0.08)
otomatik_aci['PB'] = fuzz.gaussmf(otomatik_aci.universe, 0.3, 0.1)

# =========================================================
# Kontrolör fonksiyonu
# =========================================================
# Girdi: top konumu ve hızı
# Çıktı: istenen çubuk açısı
# =========================================================
def kontrolor(top_konum, top_hiz):
    if kontrolor_tipi == 'sezgisel':
        sezgisel_kontrolor.input['konum'] = np.clip(top_konum, -1.0, 1.0)
        sezgisel_kontrolor.input['hiz'] = np.clip(top_hiz, -2.0, 2.0)
        try:
            sezgisel_kontrolor.compute()
            return sezgisel_kontrolor.output['aci']
        except:
            return -0.5 * top_konum - 0.1 * top_hiz
    else:  # otomatik
        otomatik_kontrolor.input['konum'] = np.clip(top_konum, -1.0, 1.0)
        otomatik_kontrolor.input['hiz'] = np.clip(top_hiz, -2.0, 2.0)
        try:
            otomatik_kontrolor.compute()
            return otomatik_kontrolor.output['aci']
        except:
            return -0.5 * top_konum - 0.1 * top_hiz

# =========================================================
# Simülasyon adımı (nedensel yapı)
# =========================================================
def adim():
    global top_konum, top_hiz
    global cubuk_aci_gercek, cubuk_aci_dinamik, cubuk_aci_gorsel
    global zaman, cubuk_darbesi

    # -------- Ölçüm --------
    olculen_konum = top_konum
    olculen_hiz = top_hiz

    if olcum_gurultusu_acik:
        olculen_konum += np.random.normal(0, 0.03)
        olculen_hiz += np.random.normal(0, 0.1)

    # -------- Kontrolör --------
    istenen_aci = kontrolor(olculen_konum, olculen_hiz)

    # -------- Aktüatör (motor) dinamiği --------
    zaman_sabiti = 0.1
    cubuk_aci_gercek += (istenen_aci - cubuk_aci_gercek) * dt / zaman_sabiti

    # -------- Fiziksel bozucu --------
    fiziksel_gurultu = 0.0
    if fiziksel_gurultu_acik:
        fiziksel_gurultu = (
            0.02 * np.sin(0.001 * zaman) +
            0.01 * np.random.randn()
        )

    # Çubuğa uygulanan ani darbenin sönümlenmesi
    cubuk_darbesi *= 0.95

    # -------- Çubuk açısının güncellenmesi --------
    cubuk_aci_dinamik = cubuk_aci_gorsel
    cubuk_aci_gorsel = cubuk_aci_gercek + fiziksel_gurultu + cubuk_darbesi

    # -------- Top dinamiği --------
    top_ivme = (5 / 7) * yercekimi * np.sin(cubuk_aci_dinamik)
    top_hiz += top_ivme * dt
    top_konum += top_hiz * dt

    # Topun çubuktan düşmesini engelle
    top_konum = np.clip(
        top_konum,
        -cubuk_yarim_uzunluk,
        cubuk_yarim_uzunluk
    )

    zaman += dt
    
    # Performans verilerini kaydet
    konum_gecmisi.append(top_konum)
    hiz_gecmisi.append(top_hiz)
    aci_gecmisi.append(cubuk_aci_gercek)
    zaman_gecmisi.append(zaman)
    
    # Son 1000 adımı tut (bellek yönetimi)
    if len(konum_gecmisi) > 1000:
        konum_gecmisi.pop(0)
        hiz_gecmisi.pop(0)
        aci_gecmisi.pop(0)
        zaman_gecmisi.pop(0)

# =========================================================
# Görselleştirme
# =========================================================
fig, ax = plt.subplots()
plt.subplots_adjust(bottom=0.40)

ax.set_xlim(-1.2, 1.2)
ax.set_ylim(-0.6, 0.6)
ax.set_aspect('equal')

cubuk_cizgi, = ax.plot([], [], lw=4)
top_nokta, = ax.plot([], [], 'o', markersize=14)

bilgi_yazisi = ax.text(-1.15, 0.48, "", fontsize=9)

# Kontrolör seçim butonu
ax_kontrolor = plt.axes([0.08, 0.30, 0.18, 0.06])
btn_kontrolor = Button(ax_kontrolor, "Kontrolör: Sezgisel")

def kontrolor_degistir(event):
    global kontrolor_tipi
    if kontrolor_tipi == 'sezgisel':
        kontrolor_tipi = 'otomatik'
        btn_kontrolor.label.set_text("Kontrolör: Otomatik")
    else:
        kontrolor_tipi = 'sezgisel'
        btn_kontrolor.label.set_text("Kontrolör: Sezgisel")

btn_kontrolor.on_clicked(kontrolor_degistir)

# =========================================================
# Animasyon güncelleme fonksiyonu
# =========================================================
def guncelle(frame):
    adim()

    # Çubuk çizimi
    x1 = -cubuk_yarim_uzunluk * np.cos(cubuk_aci_gorsel)
    y1 = -cubuk_yarim_uzunluk * np.sin(cubuk_aci_gorsel)
    x2 =  cubuk_yarim_uzunluk * np.cos(cubuk_aci_gorsel)
    y2 =  cubuk_yarim_uzunluk * np.sin(cubuk_aci_gorsel)
    cubuk_cizgi.set_data([x1, x2], [y1, y2])

    # Top çizimi
    top_x = top_konum * np.cos(cubuk_aci_gorsel)
    top_y = top_konum * np.sin(cubuk_aci_gorsel)
    normal_x = -np.sin(cubuk_aci_gorsel)
    normal_y =  np.cos(cubuk_aci_gorsel)

    top_nokta.set_data(
        top_x + top_yaricap * normal_x,
        top_y + top_yaricap * normal_y
    )

    bilgi_yazisi.set_text(
        f"Kontrolör: {kontrolor_tipi}\n"
        f"Ölçüm gürültüsü: {olcum_gurultusu_acik}\n"
        f"Fiziksel gürültü: {fiziksel_gurultu_acik}\n"
        f"Konum: {top_konum:.3f}\n"
        f"Hız: {top_hiz:.3f}"
    )

    return cubuk_cizgi, top_nokta, bilgi_yazisi

# =========================================================
# Buton fonksiyonları
# =========================================================
def cubuga_darbe(event):
    global cubuk_darbesi
    cubuk_darbesi = 1.0

def olcum_gurultusu_degistir(event):
    global olcum_gurultusu_acik
    olcum_gurultusu_acik = not olcum_gurultusu_acik

def fiziksel_gurultu_degistir(event):
    global fiziksel_gurultu_acik
    fiziksel_gurultu_acik = not fiziksel_gurultu_acik

def sifirla(event):
    global top_konum, top_hiz
    global cubuk_aci_gercek, cubuk_aci_dinamik, cubuk_aci_gorsel
    global zaman, cubuk_darbesi
    global konum_gecmisi, hiz_gecmisi, aci_gecmisi, zaman_gecmisi

    top_konum = 0.2
    top_hiz = 0.0
    cubuk_aci_gercek = 0.0
    cubuk_aci_dinamik = 0.0
    cubuk_aci_gorsel = 0.0
    cubuk_darbesi = 0.0
    zaman = 0.0
    
    # Performans verilerini sıfırla
    konum_gecmisi = []
    hiz_gecmisi = []
    aci_gecmisi = []
    zaman_gecmisi = []

# =========================================================
# Butonlar
# =========================================================
ax_darbe  = plt.axes([0.08, 0.22, 0.18, 0.06])
ax_olcum  = plt.axes([0.30, 0.22, 0.18, 0.06])
ax_fizik  = plt.axes([0.52, 0.22, 0.18, 0.06])
ax_reset  = plt.axes([0.74, 0.22, 0.18, 0.06])
ax_performans = plt.axes([0.08, 0.14, 0.18, 0.06])
ax_uyelik = plt.axes([0.30, 0.14, 0.18, 0.06])
ax_karsilastirma = plt.axes([0.52, 0.14, 0.18, 0.06])

btn_darbe = Button(ax_darbe,  "Çubuğa Darbe")
btn_olcum = Button(ax_olcum,  "Ölçüm Gürültüsü")
btn_fizik = Button(ax_fizik,  "Fiziksel Gürültü")
btn_reset = Button(ax_reset,  "Sıfırla")
btn_performans = Button(ax_performans, "Performans")
btn_uyelik = Button(ax_uyelik, "Üyelik Fonk.")
btn_karsilastirma = Button(ax_karsilastirma, "Karşılaştırma")

def performans_goster(event):
    if len(konum_gecmisi) < 10:
        return
    
    fig_perf, axes = plt.subplots(3, 1, figsize=(10, 8))
    
    zaman_array = np.array(zaman_gecmisi)
    konum_array = np.array(konum_gecmisi)
    hiz_array = np.array(hiz_gecmisi)
    aci_array = np.array(aci_gecmisi)
    
    # Konum grafiği
    axes[0].plot(zaman_array, konum_array, 'b-', linewidth=1.5)
    axes[0].axhline(y=0, color='r', linestyle='--', alpha=0.5)
    axes[0].set_ylabel('Konum (m)')
    axes[0].set_title('Top Konumu')
    axes[0].grid(True, alpha=0.3)
    
    # Hız grafiği
    axes[1].plot(zaman_array, hiz_array, 'g-', linewidth=1.5)
    axes[1].axhline(y=0, color='r', linestyle='--', alpha=0.5)
    axes[1].set_ylabel('Hız (m/s)')
    axes[1].set_title('Top Hızı')
    axes[1].grid(True, alpha=0.3)
    
    # Açı grafiği
    axes[2].plot(zaman_array, aci_array, 'm-', linewidth=1.5)
    axes[2].axhline(y=0, color='r', linestyle='--', alpha=0.5)
    axes[2].set_ylabel('Açı (rad)')
    axes[2].set_xlabel('Zaman (s)')
    axes[2].set_title('Çubuk Açısı')
    axes[2].grid(True, alpha=0.3)
    
    # Performans metrikleri
    if len(konum_array) > 0:
        mse = np.mean(konum_array**2)
        max_hata = np.max(np.abs(konum_array))
        ortalama_hata = np.mean(np.abs(konum_array))
        
        # Merkezlenme başarısı (0'a yakınlık)
        son_100 = konum_array[-100:] if len(konum_array) >= 100 else konum_array
        merkezlenme_basarisi = np.mean(np.abs(son_100))
        
        # Salınım analizi (işaret değişim sayısı)
        isaret_degisimleri = np.sum(np.diff(np.sign(konum_array)) != 0)
        salinim_sayisi = isaret_degisimleri / 2 if len(konum_array) > 1 else 0
        
        # Aşım miktarı (overshoot) - ilk maksimum sapma
        if len(konum_array) > 10:
            ilk_10_saniye = konum_array[:min(500, len(konum_array))]
            if len(ilk_10_saniye) > 0:
                asim_miktari = np.max(np.abs(ilk_10_saniye))
            else:
                asim_miktari = max_hata
        else:
            asim_miktari = max_hata
        
        # Kararlılık metrikleri
        son_yarim = konum_array[len(konum_array)//2:] if len(konum_array) > 10 else konum_array
        kararlilik_std = np.std(son_yarim) if len(son_yarim) > 1 else 0
        
        # Metrikleri göster
        metrik_metni = (
            f'MSE: {mse:.6f} | Max Hata: {max_hata:.4f} | Ortalama Hata: {ortalama_hata:.4f}\n'
            f'Merkezlenme: {merkezlenme_basarisi:.4f} | Salınım Sayısı: {salinim_sayisi:.1f} | '
            f'Aşım: {asim_miktari:.4f} | Kararlılık (std): {kararlilik_std:.6f}'
        )
        
        fig_perf.suptitle(
            f'Performans Analizi - {kontrolor_tipi.capitalize()} Kontrolör\n{metrik_metni}',
            fontsize=10
        )
    
    plt.tight_layout()
    plt.show()

btn_performans.on_clicked(performans_goster)

def uyelik_fonksiyonlari_goster(event):
    fig_uyelik, axes = plt.subplots(2, 3, figsize=(15, 10))
    
    if kontrolor_tipi == 'sezgisel':
        # Konum üyelik fonksiyonları
        axes[0, 0].plot(sezgisel_konum.universe, sezgisel_konum['NB'].mf, 'b', linewidth=1.5, label='NB')
        axes[0, 0].plot(sezgisel_konum.universe, sezgisel_konum['NS'].mf, 'g', linewidth=1.5, label='NS')
        axes[0, 0].plot(sezgisel_konum.universe, sezgisel_konum['Z'].mf, 'r', linewidth=1.5, label='Z')
        axes[0, 0].plot(sezgisel_konum.universe, sezgisel_konum['PS'].mf, 'm', linewidth=1.5, label='PS')
        axes[0, 0].plot(sezgisel_konum.universe, sezgisel_konum['PB'].mf, 'c', linewidth=1.5, label='PB')
        axes[0, 0].set_title('Sezgisel - Konum Üyelik Fonksiyonları')
        axes[0, 0].set_xlabel('Konum (m)')
        axes[0, 0].set_ylabel('Üyelik Derecesi')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        # Hız üyelik fonksiyonları
        axes[0, 1].plot(sezgisel_hiz.universe, sezgisel_hiz['N'].mf, 'b', linewidth=1.5, label='N')
        axes[0, 1].plot(sezgisel_hiz.universe, sezgisel_hiz['Z'].mf, 'r', linewidth=1.5, label='Z')
        axes[0, 1].plot(sezgisel_hiz.universe, sezgisel_hiz['P'].mf, 'g', linewidth=1.5, label='P')
        axes[0, 1].set_title('Sezgisel - Hız Üyelik Fonksiyonları')
        axes[0, 1].set_xlabel('Hız (m/s)')
        axes[0, 1].set_ylabel('Üyelik Derecesi')
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3)
        
        # Açı üyelik fonksiyonları
        axes[0, 2].plot(sezgisel_aci.universe, sezgisel_aci['NB'].mf, 'b', linewidth=1.5, label='NB')
        axes[0, 2].plot(sezgisel_aci.universe, sezgisel_aci['NS'].mf, 'g', linewidth=1.5, label='NS')
        axes[0, 2].plot(sezgisel_aci.universe, sezgisel_aci['Z'].mf, 'r', linewidth=1.5, label='Z')
        axes[0, 2].plot(sezgisel_aci.universe, sezgisel_aci['PS'].mf, 'm', linewidth=1.5, label='PS')
        axes[0, 2].plot(sezgisel_aci.universe, sezgisel_aci['PB'].mf, 'c', linewidth=1.5, label='PB')
        axes[0, 2].set_title('Sezgisel - Açı Üyelik Fonksiyonları')
        axes[0, 2].set_xlabel('Açı (rad)')
        axes[0, 2].set_ylabel('Üyelik Derecesi')
        axes[0, 2].legend()
        axes[0, 2].grid(True, alpha=0.3)
    else:
        # Otomatik sistem üyelik fonksiyonları
        axes[0, 0].plot(otomatik_konum.universe, otomatik_konum['NB'].mf, 'b', linewidth=1.5, label='NB')
        axes[0, 0].plot(otomatik_konum.universe, otomatik_konum['NS'].mf, 'g', linewidth=1.5, label='NS')
        axes[0, 0].plot(otomatik_konum.universe, otomatik_konum['Z'].mf, 'r', linewidth=1.5, label='Z')
        axes[0, 0].plot(otomatik_konum.universe, otomatik_konum['PS'].mf, 'm', linewidth=1.5, label='PS')
        axes[0, 0].plot(otomatik_konum.universe, otomatik_konum['PB'].mf, 'c', linewidth=1.5, label='PB')
        axes[0, 0].set_title('Otomatik - Konum Üyelik Fonksiyonları')
        axes[0, 0].set_xlabel('Konum (m)')
        axes[0, 0].set_ylabel('Üyelik Derecesi')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        axes[0, 1].plot(otomatik_hiz.universe, otomatik_hiz['N'].mf, 'b', linewidth=1.5, label='N')
        axes[0, 1].plot(otomatik_hiz.universe, otomatik_hiz['Z'].mf, 'r', linewidth=1.5, label='Z')
        axes[0, 1].plot(otomatik_hiz.universe, otomatik_hiz['P'].mf, 'g', linewidth=1.5, label='P')
        axes[0, 1].set_title('Otomatik - Hız Üyelik Fonksiyonları')
        axes[0, 1].set_xlabel('Hız (m/s)')
        axes[0, 1].set_ylabel('Üyelik Derecesi')
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3)
        
        axes[0, 2].plot(otomatik_aci.universe, otomatik_aci['NB'].mf, 'b', linewidth=1.5, label='NB')
        axes[0, 2].plot(otomatik_aci.universe, otomatik_aci['NS'].mf, 'g', linewidth=1.5, label='NS')
        axes[0, 2].plot(otomatik_aci.universe, otomatik_aci['Z'].mf, 'r', linewidth=1.5, label='Z')
        axes[0, 2].plot(otomatik_aci.universe, otomatik_aci['PS'].mf, 'm', linewidth=1.5, label='PS')
        axes[0, 2].plot(otomatik_aci.universe, otomatik_aci['PB'].mf, 'c', linewidth=1.5, label='PB')
        axes[0, 2].set_title('Otomatik - Açı Üyelik Fonksiyonları')
        axes[0, 2].set_xlabel('Açı (rad)')
        axes[0, 2].set_ylabel('Üyelik Derecesi')
        axes[0, 2].legend()
        axes[0, 2].grid(True, alpha=0.3)
    
    # Karşılaştırma grafikleri
    axes[1, 0].plot(sezgisel_konum.universe, sezgisel_konum['Z'].mf, 'b--', linewidth=2, label='Sezgisel (Triangular)')
    axes[1, 0].plot(otomatik_konum.universe, otomatik_konum['Z'].mf, 'r-', linewidth=2, label='Otomatik (Gaussian)')
    axes[1, 0].set_title('Konum - Z Üyelik Fonksiyonu Karşılaştırması')
    axes[1, 0].set_xlabel('Konum (m)')
    axes[1, 0].set_ylabel('Üyelik Derecesi')
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3)
    
    axes[1, 1].plot(sezgisel_hiz.universe, sezgisel_hiz['Z'].mf, 'b--', linewidth=2, label='Sezgisel (Triangular)')
    axes[1, 1].plot(otomatik_hiz.universe, otomatik_hiz['Z'].mf, 'r-', linewidth=2, label='Otomatik (Gaussian)')
    axes[1, 1].set_title('Hız - Z Üyelik Fonksiyonu Karşılaştırması')
    axes[1, 1].set_xlabel('Hız (m/s)')
    axes[1, 1].set_ylabel('Üyelik Derecesi')
    axes[1, 1].legend()
    axes[1, 1].grid(True, alpha=0.3)
    
    axes[1, 2].plot(sezgisel_aci.universe, sezgisel_aci['Z'].mf, 'b--', linewidth=2, label='Sezgisel (Triangular)')
    axes[1, 2].plot(otomatik_aci.universe, otomatik_aci['Z'].mf, 'r-', linewidth=2, label='Otomatik (Gaussian)')
    axes[1, 2].set_title('Açı - Z Üyelik Fonksiyonu Karşılaştırması')
    axes[1, 2].set_xlabel('Açı (rad)')
    axes[1, 2].set_ylabel('Üyelik Derecesi')
    axes[1, 2].legend()
    axes[1, 2].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()

btn_uyelik.on_clicked(uyelik_fonksiyonlari_goster)

def karsilastirma_analizi(event):
    # Her iki kontrolör için performans karşılaştırması
    fig_kars, axes = plt.subplots(3, 2, figsize=(14, 12))
    
    # Simülasyon çalıştırma fonksiyonu
    def simule_et(kontrolor_adi, kontrolor_func, gurultu_test=False):
        global kontrolor_tipi
        eski_tip = kontrolor_tipi
        kontrolor_tipi = kontrolor_adi
        
        # Sıfırla
        global top_konum, top_hiz, cubuk_aci_gercek, cubuk_aci_dinamik, cubuk_aci_gorsel, zaman, cubuk_darbesi
        top_konum = 0.2
        top_hiz = 0.0
        cubuk_aci_gercek = 0.0
        cubuk_aci_dinamik = 0.0
        cubuk_aci_gorsel = 0.0
        cubuk_darbesi = 0.0
        zaman = 0.0
        
        konum_list = []
        hiz_list = []
        zaman_list = []
        fiziksel_gurultu_test = 0.0
        
        for i in range(500):  # 10 saniye simülasyon
            olculen_konum = top_konum
            olculen_hiz = top_hiz
            
            # Gürültü testi için
            if gurultu_test:
                olculen_konum += np.random.normal(0, 0.03)
                olculen_hiz += np.random.normal(0, 0.1)
                if i == 250:  # Ortada darbe
                    fiziksel_gurultu_test = 0.5
                fiziksel_gurultu_test *= 0.95
            
            istenen_aci = kontrolor_func(olculen_konum, olculen_hiz)
            
            zaman_sabiti = 0.1
            cubuk_aci_gercek += (istenen_aci - cubuk_aci_gercek) * dt / zaman_sabiti
            cubuk_aci_dinamik = cubuk_aci_gorsel
            cubuk_aci_gorsel = cubuk_aci_gercek + fiziksel_gurultu_test
            
            top_ivme = (5 / 7) * yercekimi * np.sin(cubuk_aci_dinamik)
            top_hiz += top_ivme * dt
            top_konum += top_hiz * dt
            top_konum = np.clip(top_konum, -cubuk_yarim_uzunluk, cubuk_yarim_uzunluk)
            
            zaman += dt
            konum_list.append(top_konum)
            hiz_list.append(top_hiz)
            zaman_list.append(zaman)
        
        kontrolor_tipi = eski_tip
        return np.array(zaman_list), np.array(konum_list), np.array(hiz_list)
        return np.array(zaman_list), np.array(konum_list), np.array(hiz_list)
    
    # Normal koşullar
    zaman_sezgisel, konum_sezgisel, hiz_sezgisel = simule_et('sezgisel', lambda k, h: kontrolor(k, h), False)
    zaman_otomatik, konum_otomatik, hiz_otomatik = simule_et('otomatik', lambda k, h: kontrolor(k, h), False)
    
    # Bozucu etkiler altında
    zaman_sezgisel_g, konum_sezgisel_g, hiz_sezgisel_g = simule_et('sezgisel', lambda k, h: kontrolor(k, h), True)
    zaman_otomatik_g, konum_otomatik_g, hiz_otomatik_g = simule_et('otomatik', lambda k, h: kontrolor(k, h), True)
    
    # Konum karşılaştırması (normal)
    axes[0, 0].plot(zaman_sezgisel, konum_sezgisel, 'b-', linewidth=1.5, label='Sezgisel', alpha=0.7)
    axes[0, 0].plot(zaman_otomatik, konum_otomatik, 'r-', linewidth=1.5, label='Otomatik', alpha=0.7)
    axes[0, 0].axhline(y=0, color='g', linestyle='--', alpha=0.5)
    axes[0, 0].set_xlabel('Zaman (s)')
    axes[0, 0].set_ylabel('Konum (m)')
    axes[0, 0].set_title('Konum Karşılaştırması (Normal Koşullar)')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # Konum karşılaştırması (bozucu etkiler)
    axes[0, 1].plot(zaman_sezgisel_g, konum_sezgisel_g, 'b-', linewidth=1.5, label='Sezgisel', alpha=0.7)
    axes[0, 1].plot(zaman_otomatik_g, konum_otomatik_g, 'r-', linewidth=1.5, label='Otomatik', alpha=0.7)
    axes[0, 1].axhline(y=0, color='g', linestyle='--', alpha=0.5)
    axes[0, 1].axvline(x=5.0, color='orange', linestyle=':', alpha=0.5, label='Darbe')
    axes[0, 1].set_xlabel('Zaman (s)')
    axes[0, 1].set_ylabel('Konum (m)')
    axes[0, 1].set_title('Konum Karşılaştırması (Bozucu Etkiler)')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)
    
    # Performans metrikleri hesaplama
    def hesapla_metrikler(konum_arr):
        mse = np.mean(konum_arr**2)
        max_hata = np.max(np.abs(konum_arr))
        son_100 = konum_arr[-100:] if len(konum_arr) >= 100 else konum_arr
        merkezlenme = np.mean(np.abs(son_100))
        isaret_degisimleri = np.sum(np.diff(np.sign(konum_arr)) != 0)
        salinim = isaret_degisimleri / 2 if len(konum_arr) > 1 else 0
        ilk_10_saniye = konum_arr[:min(500, len(konum_arr))]
        asim = np.max(np.abs(ilk_10_saniye)) if len(ilk_10_saniye) > 0 else max_hata
        son_yarim = konum_arr[len(konum_arr)//2:]
        kararlilik = np.std(son_yarim) if len(son_yarim) > 1 else 0
        return mse, max_hata, merkezlenme, salinim, asim, kararlilik
    
    mse_s, max_s, merkez_s, sal_s, asim_s, kar_s = hesapla_metrikler(konum_sezgisel)
    mse_o, max_o, merkez_o, sal_o, asim_o, kar_o = hesapla_metrikler(konum_otomatik)
    
    # MSE karşılaştırması
    axes[1, 0].bar(['Sezgisel', 'Otomatik'], [mse_s, mse_o], 
                    color=['blue', 'red'], alpha=0.7)
    axes[1, 0].set_ylabel('MSE')
    axes[1, 0].set_title('Ortalama Kare Hata (MSE)')
    axes[1, 0].grid(True, alpha=0.3, axis='y')
    
    # Aşım ve Salınım karşılaştırması
    x = np.arange(2)
    width = 0.35
    axes[1, 1].bar(x - width/2, [asim_s, asim_o], width, label='Aşım', color='orange', alpha=0.7)
    axes[1, 1].bar(x + width/2, [sal_s, sal_o], width, label='Salınım Sayısı', color='purple', alpha=0.7)
    axes[1, 1].set_ylabel('Değer')
    axes[1, 1].set_title('Aşım ve Salınım Karşılaştırması')
    axes[1, 1].set_xticks(x)
    axes[1, 1].set_xticklabels(['Sezgisel', 'Otomatik'])
    axes[1, 1].legend()
    axes[1, 1].grid(True, alpha=0.3, axis='y')
    
    # Bozucu etkiler altında kararlılık
    mse_s_g, _, _, _, _, kar_s_g = hesapla_metrikler(konum_sezgisel_g)
    mse_o_g, _, _, _, _, kar_o_g = hesapla_metrikler(konum_otomatik_g)
    
    # Kararlılık karşılaştırması (normal vs bozucu)
    axes[2, 0].bar(['Sezgisel\nNormal', 'Sezgisel\nBozucu', 'Otomatik\nNormal', 'Otomatik\nBozucu'], 
                    [kar_s, kar_s_g, kar_o, kar_o_g],
                    color=['lightblue', 'blue', 'lightcoral', 'red'], alpha=0.7)
    axes[2, 0].set_ylabel('Standart Sapma')
    axes[2, 0].set_title('Kararlılık: Normal vs Bozucu Etkiler')
    axes[2, 0].grid(True, alpha=0.3, axis='y')
    
    # Merkezlenme başarısı
    axes[2, 1].bar(['Sezgisel', 'Otomatik'], [merkez_s, merkez_o],
                    color=['blue', 'red'], alpha=0.7)
    axes[2, 1].set_ylabel('Ortalama Mutlak Hata (m)')
    axes[2, 1].set_title('Merkezlenme Başarısı')
    axes[2, 1].grid(True, alpha=0.3, axis='y')
    
    fig_kars.suptitle(
        f'Detaylı Performans Karşılaştırması\n'
        f'Sezgisel MSE: {mse_s:.6f} | Otomatik MSE: {mse_o:.6f}',
        fontsize=12
    )
    
    plt.tight_layout()
    plt.show()

btn_karsilastirma.on_clicked(karsilastirma_analizi)

btn_darbe.on_clicked(cubuga_darbe)
btn_olcum.on_clicked(olcum_gurultusu_degistir)
btn_fizik.on_clicked(fiziksel_gurultu_degistir)
btn_reset.on_clicked(sifirla)

# =========================================================
# Animasyonu başlat
# =========================================================
animasyon = FuncAnimation(fig, guncelle, interval=20)
plt.show()
