"""
Performans metrikleri ve analiz fonksiyonları
"""

import numpy as np
from config import DT


def hesapla_metrikler(konum_array, hiz_array=None):
    """
    Performans metriklerini hesaplar
    
    Args:
        konum_array: Konum geçmişi dizisi
        hiz_array: Hız geçmişi dizisi (opsiyonel)
    
    Returns:
        dict: Metrikler sözlüğü
    """
    if len(konum_array) == 0:
        return {}
    
    konum_array = np.array(konum_array)
    
    # Temel metrikler
    mse = np.mean(konum_array**2)
    max_hata = np.max(np.abs(konum_array))
    ortalama_hata = np.mean(np.abs(konum_array))
    
    # Merkezlenme başarısı (son 100 adım)
    son_100 = konum_array[-100:] if len(konum_array) >= 100 else konum_array
    merkezlenme_basarisi = np.mean(np.abs(son_100))
    
    # Salınım analizi (işaret değişim sayısı)
    isaret_degisimleri = np.sum(np.diff(np.sign(konum_array)) != 0)
    salinim_sayisi = isaret_degisimleri / 2 if len(konum_array) > 1 else 0
    
    # Aşım miktarı (ilk 10 saniye = 500 adım)
    ilk_10_saniye = konum_array[:min(500, len(konum_array))]
    asim_miktari = np.max(np.abs(ilk_10_saniye)) if len(ilk_10_saniye) > 0 else max_hata
    
    # Kararlılık (son yarı simülasyonun standart sapması)
    son_yarim = konum_array[len(konum_array)//2:] if len(konum_array) > 10 else konum_array
    kararlilik_std = np.std(son_yarim) if len(son_yarim) > 1 else 0
    
    metrikler = {
        'mse': mse,
        'max_hata': max_hata,
        'ortalama_hata': ortalama_hata,
        'merkezlenme_basarisi': merkezlenme_basarisi,
        'salinim_sayisi': salinim_sayisi,
        'asim_miktari': asim_miktari,
        'kararlilik_std': kararlilik_std
    }
    
    return metrikler


def performans_durumu_degerlendir(metrikler):
    """
    Performans durumunu değerlendirir (iyi/kötü)
    
    Args:
        metrikler: Metrikler sözlüğü
    
    Returns:
        str: 'iyi', 'orta', 'kötü'
    """
    if not metrikler:
        return 'kötü'
    
    iyi_kriterler = 0
    toplam_kriter = 5
    
    if metrikler['mse'] < 0.01:
        iyi_kriterler += 1
    if metrikler['merkezlenme_basarisi'] < 0.05:
        iyi_kriterler += 1
    if metrikler['salinim_sayisi'] < 5:
        iyi_kriterler += 1
    if metrikler['asim_miktari'] < 0.3:
        iyi_kriterler += 1
    if metrikler['kararlilik_std'] < 0.01:
        iyi_kriterler += 1
    
    oran = iyi_kriterler / toplam_kriter
    
    if oran >= 0.8:
        return 'iyi'
    elif oran >= 0.5:
        return 'orta'
    else:
        return 'kötü'

