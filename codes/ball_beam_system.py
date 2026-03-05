"""
Top-çubuk sistemi fizik modeli ve simülasyon
"""

import numpy as np
from config import (
    YERCEKIMI, DT, CUBUK_YARIM_UZUNLUK, ZAMAN_SABITI,
    OLCUM_GURULTUSU_STD_KONUM, OLCUM_GURULTUSU_STD_HIZ,
    FIZIKSEL_GURULTU_AMPLITUD, FIZIKSEL_GURULTU_FREKANS, FIZIKSEL_GURULTU_STD,
    BASLANGIC_KONUM, BASLANGIC_HIZ, BASLANGIC_ACI,
    MAX_KAYIT_UZUNLUGU, DARBE_BUYUKLUGU
)


class BallBeamSystem:
    """Top-çubuk sistemi simülasyonu"""
    
    def __init__(self):
        # Sistem durum değişkenleri
        self.top_konum = BASLANGIC_KONUM
        self.top_hiz = BASLANGIC_HIZ
        self.cubuk_aci_gercek = BASLANGIC_ACI
        self.cubuk_aci_dinamik = BASLANGIC_ACI
        self.cubuk_aci_gorsel = BASLANGIC_ACI
        self.zaman = 0.0
        
        # Gürültü ve bozucular
        self.olcum_gurultusu_acik = False
        self.fiziksel_gurultu_acik = False
        self.cubuk_darbesi = 0.0
        
        # Performans kayıtları
        self.konum_gecmisi = []
        self.hiz_gecmisi = []
        self.aci_gecmisi = []
        self.zaman_gecmisi = []
    
    def adim(self, kontrolor_func):
        """
        Bir simülasyon adımı gerçekleştirir
        
        Args:
            kontrolor_func: Kontrolör fonksiyonu (top_konum, top_hiz) -> açı
        """
        # Ölçüm (gürültü ile)
        olculen_konum = self.top_konum
        olculen_hiz = self.top_hiz
        
        if self.olcum_gurultusu_acik:
            olculen_konum += np.random.normal(0, OLCUM_GURULTUSU_STD_KONUM)
            olculen_hiz += np.random.normal(0, OLCUM_GURULTUSU_STD_HIZ)
        
        # Kontrolör
        istenen_aci = kontrolor_func(olculen_konum, olculen_hiz)
        
        # Aktüatör (motor) dinamiği
        self.cubuk_aci_gercek += (istenen_aci - self.cubuk_aci_gercek) * DT / ZAMAN_SABITI
        
        # Fiziksel bozucu
        fiziksel_gurultu = 0.0
        if self.fiziksel_gurultu_acik:
            fiziksel_gurultu = (
                FIZIKSEL_GURULTU_AMPLITUD * np.sin(FIZIKSEL_GURULTU_FREKANS * self.zaman) +
                FIZIKSEL_GURULTU_STD * np.random.randn()
            )
        
        # Çubuğa uygulanan ani darbenin sönümlenmesi
        self.cubuk_darbesi *= 0.95
        
        # Çubuk açısının güncellenmesi
        self.cubuk_aci_dinamik = self.cubuk_aci_gorsel
        self.cubuk_aci_gorsel = self.cubuk_aci_gercek + fiziksel_gurultu + self.cubuk_darbesi
        
        # Top dinamiği
        top_ivme = (5 / 7) * YERCEKIMI * np.sin(self.cubuk_aci_dinamik)
        self.top_hiz += top_ivme * DT
        self.top_konum += self.top_hiz * DT
        
        # Topun çubuktan düşmesini engelle
        self.top_konum = np.clip(
            self.top_konum,
            -CUBUK_YARIM_UZUNLUK,
            CUBUK_YARIM_UZUNLUK
        )
        
        self.zaman += DT
        
        # Performans verilerini kaydet
        self.konum_gecmisi.append(self.top_konum)
        self.hiz_gecmisi.append(self.top_hiz)
        self.aci_gecmisi.append(self.cubuk_aci_gercek)
        self.zaman_gecmisi.append(self.zaman)
        
        # Son N adımı tut (bellek yönetimi)
        if len(self.konum_gecmisi) > MAX_KAYIT_UZUNLUGU:
            self.konum_gecmisi.pop(0)
            self.hiz_gecmisi.pop(0)
            self.aci_gecmisi.pop(0)
            self.zaman_gecmisi.pop(0)
    
    def sifirla(self):
        """Sistemi başlangıç durumuna sıfırlar"""
        self.top_konum = BASLANGIC_KONUM
        self.top_hiz = BASLANGIC_HIZ
        self.cubuk_aci_gercek = BASLANGIC_ACI
        self.cubuk_aci_dinamik = BASLANGIC_ACI
        self.cubuk_aci_gorsel = BASLANGIC_ACI
        self.cubuk_darbesi = 0.0
        self.zaman = 0.0
        
        # Performans verilerini sıfırla
        self.konum_gecmisi = []
        self.hiz_gecmisi = []
        self.aci_gecmisi = []
        self.zaman_gecmisi = []
    
    def cubuga_darbe_uygula(self):
        """Çubuğa ani darbe uygular"""
        self.cubuk_darbesi = DARBE_BUYUKLUGU
    
    def olcum_gurultusu_degistir(self):
        """Ölçüm gürültüsünü aç/kapa"""
        self.olcum_gurultusu_acik = not self.olcum_gurultusu_acik
    
    def fiziksel_gurultu_degistir(self):
        """Fiziksel gürültüyü aç/kapa"""
        self.fiziksel_gurultu_acik = not self.fiziksel_gurultu_acik

