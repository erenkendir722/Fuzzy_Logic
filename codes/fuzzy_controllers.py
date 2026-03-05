"""
Bulanık kontrolör modülleri
Sezgisel ve otomatik bulanık kontrolörlerin tanımları
"""

import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
from config import KONUM_MIN, KONUM_MAX, HIZ_MIN, HIZ_MAX, ACI_MIN, ACI_MAX


class SezgiselBulanikKontrolor:
    """Sezgisel olarak tasarlanmış bulanık kontrolör"""
    
    def __init__(self):
        self.konum = ctrl.Antecedent(np.arange(KONUM_MIN, KONUM_MAX + 0.01, 0.01), 'konum')
        self.hiz = ctrl.Antecedent(np.arange(HIZ_MIN, HIZ_MAX + 0.01, 0.01), 'hiz')
        self.aci = ctrl.Consequent(np.arange(ACI_MIN, ACI_MAX + 0.01, 0.01), 'aci')
        
        self._tanimla_uyelik_fonksiyonlari()
        self._tanimla_kurallar()
        
        self.kontrol_sistemi = ctrl.ControlSystem(self.kurallar)
        self.kontrolor = ctrl.ControlSystemSimulation(self.kontrol_sistemi)
    
    def _tanimla_uyelik_fonksiyonlari(self):
        """Üyelik fonksiyonlarını tanımlar"""
        # Konum üyelik fonksiyonları (Triangular)
        self.konum['NB'] = fuzz.trimf(self.konum.universe, [-1.0, -0.8, -0.4])
        self.konum['NS'] = fuzz.trimf(self.konum.universe, [-0.6, -0.3, 0.0])
        self.konum['Z'] = fuzz.trimf(self.konum.universe, [-0.2, 0.0, 0.2])
        self.konum['PS'] = fuzz.trimf(self.konum.universe, [0.0, 0.3, 0.6])
        self.konum['PB'] = fuzz.trimf(self.konum.universe, [0.4, 0.8, 1.0])
        
        # Hız üyelik fonksiyonları (Triangular)
        self.hiz['N'] = fuzz.trimf(self.hiz.universe, [-2.0, -1.0, 0.0])
        self.hiz['Z'] = fuzz.trimf(self.hiz.universe, [-0.5, 0.0, 0.5])
        self.hiz['P'] = fuzz.trimf(self.hiz.universe, [0.0, 1.0, 2.0])
        
        # Açı üyelik fonksiyonları (Triangular)
        self.aci['NB'] = fuzz.trimf(self.aci.universe, [-0.5, -0.4, -0.2])
        self.aci['NS'] = fuzz.trimf(self.aci.universe, [-0.3, -0.15, 0.0])
        self.aci['Z'] = fuzz.trimf(self.aci.universe, [-0.1, 0.0, 0.1])
        self.aci['PS'] = fuzz.trimf(self.aci.universe, [0.0, 0.15, 0.3])
        self.aci['PB'] = fuzz.trimf(self.aci.universe, [0.2, 0.4, 0.5])
    
    def _tanimla_kurallar(self):
        """Kural tabanını tanımlar"""
        self.kurallar = [
            ctrl.Rule(self.konum['NB'] & self.hiz['N'], self.aci['PB']),
            ctrl.Rule(self.konum['NB'] & self.hiz['Z'], self.aci['PB']),
            ctrl.Rule(self.konum['NB'] & self.hiz['P'], self.aci['PS']),
            
            ctrl.Rule(self.konum['NS'] & self.hiz['N'], self.aci['PB']),
            ctrl.Rule(self.konum['NS'] & self.hiz['Z'], self.aci['PS']),
            ctrl.Rule(self.konum['NS'] & self.hiz['P'], self.aci['Z']),
            
            ctrl.Rule(self.konum['Z'] & self.hiz['N'], self.aci['PS']),
            ctrl.Rule(self.konum['Z'] & self.hiz['Z'], self.aci['Z']),
            ctrl.Rule(self.konum['Z'] & self.hiz['P'], self.aci['NS']),
            
            ctrl.Rule(self.konum['PS'] & self.hiz['N'], self.aci['Z']),
            ctrl.Rule(self.konum['PS'] & self.hiz['Z'], self.aci['NS']),
            ctrl.Rule(self.konum['PS'] & self.hiz['P'], self.aci['NB']),
            
            ctrl.Rule(self.konum['PB'] & self.hiz['N'], self.aci['NS']),
            ctrl.Rule(self.konum['PB'] & self.hiz['Z'], self.aci['NB']),
            ctrl.Rule(self.konum['PB'] & self.hiz['P'], self.aci['NB']),
        ]
    
    def hesapla(self, top_konum, top_hiz):
        """Kontrolör çıktısını hesaplar"""
        self.kontrolor.input['konum'] = np.clip(top_konum, KONUM_MIN, KONUM_MAX)
        self.kontrolor.input['hiz'] = np.clip(top_hiz, HIZ_MIN, HIZ_MAX)
        try:
            self.kontrolor.compute()
            return self.kontrolor.output['aci']
        except:
            # Fallback: PD kontrolör
            return -0.5 * top_konum - 0.1 * top_hiz


class OtomatikBulanikKontrolor:
    """Otomatik yöntemlerle tasarlanmış bulanık kontrolör"""
    
    def __init__(self):
        self.konum = ctrl.Antecedent(np.arange(KONUM_MIN, KONUM_MAX + 0.01, 0.01), 'konum')
        self.hiz = ctrl.Antecedent(np.arange(HIZ_MIN, HIZ_MAX + 0.01, 0.01), 'hiz')
        self.aci = ctrl.Consequent(np.arange(ACI_MIN, ACI_MAX + 0.01, 0.01), 'aci')
        
        self._tanimla_uyelik_fonksiyonlari()
        self._tanimla_kurallar()
        
        self.kontrol_sistemi = ctrl.ControlSystem(self.kurallar)
        self.kontrolor = ctrl.ControlSystemSimulation(self.kontrol_sistemi)
    
    def _tanimla_uyelik_fonksiyonlari(self):
        """Gaussian üyelik fonksiyonlarını tanımlar"""
        # Konum üyelik fonksiyonları (Gaussian)
        self.konum['NB'] = fuzz.gaussmf(self.konum.universe, -0.7, 0.2)
        self.konum['NS'] = fuzz.gaussmf(self.konum.universe, -0.3, 0.15)
        self.konum['Z'] = fuzz.gaussmf(self.konum.universe, 0.0, 0.15)
        self.konum['PS'] = fuzz.gaussmf(self.konum.universe, 0.3, 0.15)
        self.konum['PB'] = fuzz.gaussmf(self.konum.universe, 0.7, 0.2)
        
        # Hız üyelik fonksiyonları (Gaussian)
        self.hiz['N'] = fuzz.gaussmf(self.hiz.universe, -0.8, 0.4)
        self.hiz['Z'] = fuzz.gaussmf(self.hiz.universe, 0.0, 0.3)
        self.hiz['P'] = fuzz.gaussmf(self.hiz.universe, 0.8, 0.4)
        
        # Açı üyelik fonksiyonları (Gaussian)
        self.aci['NB'] = fuzz.gaussmf(self.aci.universe, -0.3, 0.1)
        self.aci['NS'] = fuzz.gaussmf(self.aci.universe, -0.15, 0.08)
        self.aci['Z'] = fuzz.gaussmf(self.aci.universe, 0.0, 0.08)
        self.aci['PS'] = fuzz.gaussmf(self.aci.universe, 0.15, 0.08)
        self.aci['PB'] = fuzz.gaussmf(self.aci.universe, 0.3, 0.1)
    
    def _tanimla_kurallar(self):
        """Otomatik kural matrisi ile kuralları tanımlar"""
        # Kural matrisi: [konum][hiz] -> açı
        kural_matrisi = [
            ['PB', 'PB', 'PS'],  # NB konum
            ['PB', 'PS', 'Z'],   # NS konum
            ['PS', 'Z', 'NS'],   # Z konum
            ['Z', 'NS', 'NB'],   # PS konum
            ['NS', 'NB', 'NB']   # PB konum
        ]
        
        konum_etiketleri = ['NB', 'NS', 'Z', 'PS', 'PB']
        hiz_etiketleri = ['N', 'Z', 'P']
        
        self.kurallar = []
        for i, konum_etiket in enumerate(konum_etiketleri):
            for j, hiz_etiket in enumerate(hiz_etiketleri):
                aci_etiket = kural_matrisi[i][j]
                self.kurallar.append(
                    ctrl.Rule(self.konum[konum_etiket] & self.hiz[hiz_etiket], 
                             self.aci[aci_etiket])
                )
    
    def hesapla(self, top_konum, top_hiz):
        """Kontrolör çıktısını hesaplar"""
        self.kontrolor.input['konum'] = np.clip(top_konum, KONUM_MIN, KONUM_MAX)
        self.kontrolor.input['hiz'] = np.clip(top_hiz, HIZ_MIN, HIZ_MAX)
        try:
            self.kontrolor.compute()
            return self.kontrolor.output['aci']
        except:
            # Fallback: PD kontrolör
            return -0.5 * top_konum - 0.1 * top_hiz

