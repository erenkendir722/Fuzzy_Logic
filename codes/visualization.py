"""
Görselleştirme ve grafik fonksiyonları
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Button
from config import CUBUK_YARIM_UZUNLUK, TOP_YARICAP
from performance_metrics import hesapla_metrikler, performans_durumu_degerlendir


class BallBeamVisualization:
    """Top-çubuk sistemi görselleştirmesi"""
    
    def __init__(self, system, kontrolor_func_getter, kontrolor_tipi_getter):
        """
        Args:
            system: BallBeamSystem örneği
            kontrolor_func_getter: Kontrolör fonksiyonunu döndüren fonksiyon
            kontrolor_tipi_getter: Kontrolör tipini döndüren fonksiyon
        """
        self.system = system
        self.kontrolor_func_getter = kontrolor_func_getter
        self.kontrolor_tipi_getter = kontrolor_tipi_getter
        
        self.fig, self.ax = plt.subplots(figsize=(8, 7))
        plt.subplots_adjust(bottom=0.30, top=0.85)
        
        self.ax.set_xlim(-1.2, 1.2)
        self.ax.set_ylim(-0.6, 0.6)
        self.ax.set_aspect('equal')
        
        self.cubuk_cizgi, = self.ax.plot([], [], lw=4)
        self.top_nokta, = self.ax.plot([], [], 'o', markersize=14)
        
        # Bilgi yazısını grafik alanının dışına (üst kısma) taşı
        self.bilgi_yazisi = self.fig.text(0.02, 0.92, "", fontsize=10, 
                                           verticalalignment='top',
                                           fontfamily='monospace',
                                           bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        
        self._olustur_butonlar()
        self.animasyon = None
    
    def _olustur_butonlar(self):
        """Butonları oluşturur"""
        # Kontrolör seçim butonu
        ax_kontrolor = plt.axes([0.08, 0.20, 0.18, 0.05])
        self.btn_kontrolor = Button(ax_kontrolor, "Kontrolör: Sezgisel")
        # Handler main.py'de ayarlanacak (şimdilik boş bırakılıyor)
        
        # Diğer butonlar - daha düzgün yerleşim
        ax_darbe = plt.axes([0.08, 0.13, 0.18, 0.05])
        ax_olcum = plt.axes([0.30, 0.13, 0.18, 0.05])
        ax_fizik = plt.axes([0.52, 0.13, 0.18, 0.05])
        ax_reset = plt.axes([0.74, 0.13, 0.18, 0.05])
        ax_performans = plt.axes([0.08, 0.06, 0.18, 0.05])
        ax_uyelik = plt.axes([0.30, 0.06, 0.18, 0.05])
        ax_karsilastirma = plt.axes([0.52, 0.06, 0.18, 0.05])
        
        self.btn_darbe = Button(ax_darbe, "Çubuğa Darbe")
        self.btn_olcum = Button(ax_olcum, "Ölçüm Gürültüsü")
        self.btn_fizik = Button(ax_fizik, "Fiziksel Gürültü")
        self.btn_reset = Button(ax_reset, "Sıfırla")
        self.btn_performans = Button(ax_performans, "Performans")
        self.btn_uyelik = Button(ax_uyelik, "Üyelik Fonk.")
        self.btn_karsilastirma = Button(ax_karsilastirma, "Karşılaştırma")
        
        # Event handler'ları düzgün şekilde bağla
        self.btn_darbe.on_clicked(self._darbe_handler)
        self.btn_olcum.on_clicked(self._olcum_handler)
        self.btn_fizik.on_clicked(self._fizik_handler)
        self.btn_reset.on_clicked(self._reset_handler)
        self.btn_performans.on_clicked(self._performans_goster)
        self.btn_uyelik.on_clicked(self._uyelik_fonksiyonlari_goster)
        self.btn_karsilastirma.on_clicked(self._karsilastirma_analizi)
    
    def _darbe_handler(self, event):
        """Darbe butonu handler"""
        print("Darbe butonuna tıklandı!")
        self.system.cubuga_darbe_uygula()
    
    def _olcum_handler(self, event):
        """Ölçüm gürültüsü butonu handler"""
        print(f"Ölçüm gürültüsü: {self.system.olcum_gurultusu_acik} -> {not self.system.olcum_gurultusu_acik}")
        self.system.olcum_gurultusu_degistir()
    
    def _fizik_handler(self, event):
        """Fiziksel gürültü butonu handler"""
        print(f"Fiziksel gürültü: {self.system.fiziksel_gurultu_acik} -> {not self.system.fiziksel_gurultu_acik}")
        self.system.fiziksel_gurultu_degistir()
    
    def _reset_handler(self, event):
        """Reset butonu handler"""
        print("Reset butonuna tıklandı!")
        self.system.sifirla()
    
    def _kontrolor_degistir(self, event):
        """Kontrolör tipini değiştirir (buton metnini günceller)"""
        tip = self.kontrolor_tipi_getter()
        if tip == 'sezgisel':
            self.btn_kontrolor.label.set_text("Kontrolör: Otomatik")
        else:
            self.btn_kontrolor.label.set_text("Kontrolör: Sezgisel")
    
    def guncelle(self, frame):
        """Animasyon güncelleme fonksiyonu"""
        kontrolor_func = self.kontrolor_func_getter()
        self.system.adim(kontrolor_func)
        
        # Çubuk çizimi
        x1 = -CUBUK_YARIM_UZUNLUK * np.cos(self.system.cubuk_aci_gorsel)
        y1 = -CUBUK_YARIM_UZUNLUK * np.sin(self.system.cubuk_aci_gorsel)
        x2 = CUBUK_YARIM_UZUNLUK * np.cos(self.system.cubuk_aci_gorsel)
        y2 = CUBUK_YARIM_UZUNLUK * np.sin(self.system.cubuk_aci_gorsel)
        self.cubuk_cizgi.set_data([x1, x2], [y1, y2])
        
        # Top çizimi
        top_x = self.system.top_konum * np.cos(self.system.cubuk_aci_gorsel)
        top_y = self.system.top_konum * np.sin(self.system.cubuk_aci_gorsel)
        normal_x = -np.sin(self.system.cubuk_aci_gorsel)
        normal_y = np.cos(self.system.cubuk_aci_gorsel)
        
        self.top_nokta.set_data(
            [top_x + TOP_YARICAP * normal_x],
            [top_y + TOP_YARICAP * normal_y]
        )
        
        # Performans durumu hesapla
        performans_durumu = ""
        if len(self.system.konum_gecmisi) >= 50:
            metrikler = hesapla_metrikler(self.system.konum_gecmisi)
            durum = performans_durumu_degerlendir(metrikler)
            durum_gosterge = {"iyi": "[+]", "orta": "[~]", "kötü": "[-]"}
            performans_durumu = f"\nPerformans: {durum_gosterge.get(durum, '')} {durum.upper()}"
        
        # Bilgi metni
        self.bilgi_yazisi.set_text(
            f"Kontrolör: {self.kontrolor_tipi_getter()}\n"
            f"Ölçüm gürültüsü: {self.system.olcum_gurultusu_acik}\n"
            f"Fiziksel gürültü: {self.system.fiziksel_gurultu_acik}\n"
            f"Konum: {self.system.top_konum:.3f}\n"
            f"Hız: {self.system.top_hiz:.3f}"
            f"{performans_durumu}"
        )
        
        return self.cubuk_cizgi, self.top_nokta, self.bilgi_yazisi
    
    def _baslangic_cizimi(self):
        """İlk çizimi yapar"""
        # Çubuk çizimi
        x1 = -CUBUK_YARIM_UZUNLUK * np.cos(self.system.cubuk_aci_gorsel)
        y1 = -CUBUK_YARIM_UZUNLUK * np.sin(self.system.cubuk_aci_gorsel)
        x2 = CUBUK_YARIM_UZUNLUK * np.cos(self.system.cubuk_aci_gorsel)
        y2 = CUBUK_YARIM_UZUNLUK * np.sin(self.system.cubuk_aci_gorsel)
        self.cubuk_cizgi.set_data([x1, x2], [y1, y2])
        
        # Top çizimi
        top_x = self.system.top_konum * np.cos(self.system.cubuk_aci_gorsel)
        top_y = self.system.top_konum * np.sin(self.system.cubuk_aci_gorsel)
        normal_x = -np.sin(self.system.cubuk_aci_gorsel)
        normal_y = np.cos(self.system.cubuk_aci_gorsel)
        
        self.top_nokta.set_data(
            [top_x + TOP_YARICAP * normal_x],
            [top_y + TOP_YARICAP * normal_y]
        )
        
        # Bilgi metni
        self.bilgi_yazisi.set_text(
            f"Kontrolör: {self.kontrolor_tipi_getter()}\n"
            f"Ölçüm gürültüsü: {self.system.olcum_gurultusu_acik}\n"
            f"Fiziksel gürültü: {self.system.fiziksel_gurultu_acik}\n"
            f"Konum: {self.system.top_konum:.3f}\n"
            f"Hız: {self.system.top_hiz:.3f}"
        )
        
        self.fig.canvas.draw()
    
    def _performans_goster(self, event):
        """Performans grafiklerini gösterir"""
        if len(self.system.konum_gecmisi) < 10:
            return
        
        fig_perf, axes = plt.subplots(3, 1, figsize=(8, 6))
        
        zaman_array = np.array(self.system.zaman_gecmisi)
        konum_array = np.array(self.system.konum_gecmisi)
        hiz_array = np.array(self.system.hiz_gecmisi)
        aci_array = np.array(self.system.aci_gecmisi)
        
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
        metrikler = hesapla_metrikler(konum_array)
        if metrikler:
            metrik_metni = (
                f'MSE: {metrikler["mse"]:.6f} | Max Hata: {metrikler["max_hata"]:.4f} | '
                f'Ortalama Hata: {metrikler["ortalama_hata"]:.4f}\n'
                f'Merkezlenme: {metrikler["merkezlenme_basarisi"]:.4f} | '
                f'Salınım Sayısı: {metrikler["salinim_sayisi"]:.1f} | '
                f'Aşım: {metrikler["asim_miktari"]:.4f} | '
                f'Kararlılık (std): {metrikler["kararlilik_std"]:.6f}'
            )
            
            fig_perf.suptitle(
                f'Performans Analizi - {self.kontrolor_tipi_getter().capitalize()} Kontrolör\n{metrik_metni}',
                fontsize=10
            )
        
        plt.tight_layout()
        plt.show()
    
    def _uyelik_fonksiyonlari_goster(self, event):
        """Üyelik fonksiyonlarını gösterir"""
        from fuzzy_controllers import SezgiselBulanikKontrolor, OtomatikBulanikKontrolor
        
        sezgisel = SezgiselBulanikKontrolor()
        otomatik = OtomatikBulanikKontrolor()
        
        fig_uyelik, axes = plt.subplots(2, 3, figsize=(10, 6))
        
        tip = self.kontrolor_tipi_getter()
        if tip == 'sezgisel':
            # Sezgisel sistem üyelik fonksiyonları
            axes[0, 0].plot(sezgisel.konum.universe, sezgisel.konum['NB'].mf, 'b', linewidth=1.5, label='NB')
            axes[0, 0].plot(sezgisel.konum.universe, sezgisel.konum['NS'].mf, 'g', linewidth=1.5, label='NS')
            axes[0, 0].plot(sezgisel.konum.universe, sezgisel.konum['Z'].mf, 'r', linewidth=1.5, label='Z')
            axes[0, 0].plot(sezgisel.konum.universe, sezgisel.konum['PS'].mf, 'm', linewidth=1.5, label='PS')
            axes[0, 0].plot(sezgisel.konum.universe, sezgisel.konum['PB'].mf, 'c', linewidth=1.5, label='PB')
            axes[0, 0].set_title('Sezgisel - Konum Üyelik Fonksiyonları')
            axes[0, 0].set_xlabel('Konum (m)')
            axes[0, 0].set_ylabel('Üyelik Derecesi')
            axes[0, 0].legend()
            axes[0, 0].grid(True, alpha=0.3)
            
            axes[0, 1].plot(sezgisel.hiz.universe, sezgisel.hiz['N'].mf, 'b', linewidth=1.5, label='N')
            axes[0, 1].plot(sezgisel.hiz.universe, sezgisel.hiz['Z'].mf, 'r', linewidth=1.5, label='Z')
            axes[0, 1].plot(sezgisel.hiz.universe, sezgisel.hiz['P'].mf, 'g', linewidth=1.5, label='P')
            axes[0, 1].set_title('Sezgisel - Hız Üyelik Fonksiyonları')
            axes[0, 1].set_xlabel('Hız (m/s)')
            axes[0, 1].set_ylabel('Üyelik Derecesi')
            axes[0, 1].legend()
            axes[0, 1].grid(True, alpha=0.3)
            
            axes[0, 2].plot(sezgisel.aci.universe, sezgisel.aci['NB'].mf, 'b', linewidth=1.5, label='NB')
            axes[0, 2].plot(sezgisel.aci.universe, sezgisel.aci['NS'].mf, 'g', linewidth=1.5, label='NS')
            axes[0, 2].plot(sezgisel.aci.universe, sezgisel.aci['Z'].mf, 'r', linewidth=1.5, label='Z')
            axes[0, 2].plot(sezgisel.aci.universe, sezgisel.aci['PS'].mf, 'm', linewidth=1.5, label='PS')
            axes[0, 2].plot(sezgisel.aci.universe, sezgisel.aci['PB'].mf, 'c', linewidth=1.5, label='PB')
            axes[0, 2].set_title('Sezgisel - Açı Üyelik Fonksiyonları')
            axes[0, 2].set_xlabel('Açı (rad)')
            axes[0, 2].set_ylabel('Üyelik Derecesi')
            axes[0, 2].legend()
            axes[0, 2].grid(True, alpha=0.3)
        else:
            # Otomatik sistem üyelik fonksiyonları
            axes[0, 0].plot(otomatik.konum.universe, otomatik.konum['NB'].mf, 'b', linewidth=1.5, label='NB')
            axes[0, 0].plot(otomatik.konum.universe, otomatik.konum['NS'].mf, 'g', linewidth=1.5, label='NS')
            axes[0, 0].plot(otomatik.konum.universe, otomatik.konum['Z'].mf, 'r', linewidth=1.5, label='Z')
            axes[0, 0].plot(otomatik.konum.universe, otomatik.konum['PS'].mf, 'm', linewidth=1.5, label='PS')
            axes[0, 0].plot(otomatik.konum.universe, otomatik.konum['PB'].mf, 'c', linewidth=1.5, label='PB')
            axes[0, 0].set_title('Otomatik - Konum Üyelik Fonksiyonları')
            axes[0, 0].set_xlabel('Konum (m)')
            axes[0, 0].set_ylabel('Üyelik Derecesi')
            axes[0, 0].legend()
            axes[0, 0].grid(True, alpha=0.3)
            
            axes[0, 1].plot(otomatik.hiz.universe, otomatik.hiz['N'].mf, 'b', linewidth=1.5, label='N')
            axes[0, 1].plot(otomatik.hiz.universe, otomatik.hiz['Z'].mf, 'r', linewidth=1.5, label='Z')
            axes[0, 1].plot(otomatik.hiz.universe, otomatik.hiz['P'].mf, 'g', linewidth=1.5, label='P')
            axes[0, 1].set_title('Otomatik - Hız Üyelik Fonksiyonları')
            axes[0, 1].set_xlabel('Hız (m/s)')
            axes[0, 1].set_ylabel('Üyelik Derecesi')
            axes[0, 1].legend()
            axes[0, 1].grid(True, alpha=0.3)
            
            axes[0, 2].plot(otomatik.aci.universe, otomatik.aci['NB'].mf, 'b', linewidth=1.5, label='NB')
            axes[0, 2].plot(otomatik.aci.universe, otomatik.aci['NS'].mf, 'g', linewidth=1.5, label='NS')
            axes[0, 2].plot(otomatik.aci.universe, otomatik.aci['Z'].mf, 'r', linewidth=1.5, label='Z')
            axes[0, 2].plot(otomatik.aci.universe, otomatik.aci['PS'].mf, 'm', linewidth=1.5, label='PS')
            axes[0, 2].plot(otomatik.aci.universe, otomatik.aci['PB'].mf, 'c', linewidth=1.5, label='PB')
            axes[0, 2].set_title('Otomatik - Açı Üyelik Fonksiyonları')
            axes[0, 2].set_xlabel('Açı (rad)')
            axes[0, 2].set_ylabel('Üyelik Derecesi')
            axes[0, 2].legend()
            axes[0, 2].grid(True, alpha=0.3)
        
        # Karşılaştırma grafikleri
        axes[1, 0].plot(sezgisel.konum.universe, sezgisel.konum['Z'].mf, 'b--', linewidth=2, label='Sezgisel (Triangular)')
        axes[1, 0].plot(otomatik.konum.universe, otomatik.konum['Z'].mf, 'r-', linewidth=2, label='Otomatik (Gaussian)')
        axes[1, 0].set_title('Konum - Z Üyelik Fonksiyonu Karşılaştırması')
        axes[1, 0].set_xlabel('Konum (m)')
        axes[1, 0].set_ylabel('Üyelik Derecesi')
        axes[1, 0].legend()
        axes[1, 0].grid(True, alpha=0.3)
        
        axes[1, 1].plot(sezgisel.hiz.universe, sezgisel.hiz['Z'].mf, 'b--', linewidth=2, label='Sezgisel (Triangular)')
        axes[1, 1].plot(otomatik.hiz.universe, otomatik.hiz['Z'].mf, 'r-', linewidth=2, label='Otomatik (Gaussian)')
        axes[1, 1].set_title('Hız - Z Üyelik Fonksiyonu Karşılaştırması')
        axes[1, 1].set_xlabel('Hız (m/s)')
        axes[1, 1].set_ylabel('Üyelik Derecesi')
        axes[1, 1].legend()
        axes[1, 1].grid(True, alpha=0.3)
        
        axes[1, 2].plot(sezgisel.aci.universe, sezgisel.aci['Z'].mf, 'b--', linewidth=2, label='Sezgisel (Triangular)')
        axes[1, 2].plot(otomatik.aci.universe, otomatik.aci['Z'].mf, 'r-', linewidth=2, label='Otomatik (Gaussian)')
        axes[1, 2].set_title('Açı - Z Üyelik Fonksiyonu Karşılaştırması')
        axes[1, 2].set_xlabel('Açı (rad)')
        axes[1, 2].set_ylabel('Üyelik Derecesi')
        axes[1, 2].legend()
        axes[1, 2].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.show()
    
    def _karsilastirma_analizi(self, event):
        """Karşılaştırma analizini gösterir"""
        from ball_beam_system import BallBeamSystem
        from fuzzy_controllers import SezgiselBulanikKontrolor, OtomatikBulanikKontrolor
        
        sezgisel_kontrolor = SezgiselBulanikKontrolor()
        otomatik_kontrolor = OtomatikBulanikKontrolor()
        
        fig_kars, axes = plt.subplots(3, 2, figsize=(10, 8))
        
        def simule_et(kontrolor_func, gurultu_test=False):
            """Simülasyon çalıştırır"""
            sim_system = BallBeamSystem()
            sim_system.top_konum = 0.2
            sim_system.olcum_gurultusu_acik = gurultu_test
            sim_system.fiziksel_gurultu_acik = gurultu_test
            
            konum_list = []
            hiz_list = []
            zaman_list = []
            fiziksel_gurultu_test = 0.0
            
            for i in range(500):  # 10 saniye simülasyon
                sim_system.adim(kontrolor_func)
                if gurultu_test and i == 250:
                    fiziksel_gurultu_test = 0.5
                fiziksel_gurultu_test *= 0.95
                if gurultu_test:
                    sim_system.cubuk_aci_gorsel += fiziksel_gurultu_test
                
                konum_list.append(sim_system.top_konum)
                hiz_list.append(sim_system.top_hiz)
                zaman_list.append(sim_system.zaman)
            
            return np.array(zaman_list), np.array(konum_list), np.array(hiz_list)
        
        # Normal koşullar
        zaman_sezgisel, konum_sezgisel, hiz_sezgisel = simule_et(
            lambda k, h: sezgisel_kontrolor.hesapla(k, h), False
        )
        zaman_otomatik, konum_otomatik, hiz_otomatik = simule_et(
            lambda k, h: otomatik_kontrolor.hesapla(k, h), False
        )
        
        # Bozucu etkiler altında
        zaman_sezgisel_g, konum_sezgisel_g, hiz_sezgisel_g = simule_et(
            lambda k, h: sezgisel_kontrolor.hesapla(k, h), True
        )
        zaman_otomatik_g, konum_otomatik_g, hiz_otomatik_g = simule_et(
            lambda k, h: otomatik_kontrolor.hesapla(k, h), True
        )
        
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
        
        # Metrikleri hesapla
        def hesapla_metrikler_simple(konum_arr):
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
        
        mse_s, max_s, merkez_s, sal_s, asim_s, kar_s = hesapla_metrikler_simple(konum_sezgisel)
        mse_o, max_o, merkez_o, sal_o, asim_o, kar_o = hesapla_metrikler_simple(konum_otomatik)
        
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
        _, _, _, _, _, kar_s_g = hesapla_metrikler_simple(konum_sezgisel_g)
        _, _, _, _, _, kar_o_g = hesapla_metrikler_simple(konum_otomatik_g)
        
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
    
    def baslat(self):
        """Animasyonu başlatır"""
        # İlk çizimi yap
        self._baslangic_cizimi()
        
        # Animasyonu başlat
        self.animasyon = FuncAnimation(
            self.fig, 
            self.guncelle, 
            interval=20,
            blit=False,  # blit=False çünkü text güncelleniyor
            cache_frame_data=False
        )
        
        print("Animasyon başlatıldı!")
        plt.show()

