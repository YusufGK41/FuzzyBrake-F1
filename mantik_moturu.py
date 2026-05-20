import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

islaklik = ctrl.Antecedent(np.arange(0, 101, 1), 'pist_islakligi') 
sicaklik = ctrl.Antecedent(np.arange(40, 161, 1), 'lastik_sicakligi') 
mesafe = ctrl.Antecedent(np.arange(0, 201, 1), 'mesafe') 

cikis = ctrl.Consequent(np.arange(0, 101, 1), 'mudahale_orani') 

# -- Pist Islaklığı --
islaklik['kuru'] = fuzz.trapmf(islaklik.universe, [0, 0, 10, 20])
islaklik['nemli'] = fuzz.trimf(islaklik.universe, [10, 30, 60])
islaklik['islak'] = fuzz.trapmf(islaklik.universe, [40, 70, 100, 100])

# -- Lastik Sıcaklığı --
sicaklik['soguk'] = fuzz.trapmf(sicaklik.universe, [40, 40, 70, 85])
sicaklik['ideal'] = fuzz.trimf(sicaklik.universe, [75, 100, 115])
sicaklik['asiri_isinmis'] = fuzz.trapmf(sicaklik.universe, [110, 130, 160, 160])

# -- Mesafe --
mesafe['kritik'] = fuzz.trapmf(mesafe.universe, [0, 0, 20, 40])
mesafe['orta'] = fuzz.trimf(mesafe.universe, [30, 60, 90])
mesafe['uzak'] = fuzz.trapmf(mesafe.universe, [70, 120, 200, 200])

# -- ÇIKIŞ: Fren/Müdahale Oranı --
cikis['pasif'] = fuzz.trapmf(cikis.universe, [0, 0, 15, 30])
cikis['hafif'] = fuzz.trimf(cikis.universe, [20, 40, 60])
cikis['orta'] = fuzz.trimf(cikis.universe, [50, 70, 90])
cikis['tam_guc'] = fuzz.trapmf(cikis.universe, [80, 95, 100, 100])



# 3. KURAL TABANI (RULE BASE) - 27 Kural
# Kural Mantığı: EĞER (Islaklık X) VE (Sıcaklık Y) VE (Mesafe Z) İSE (Çıkış W)

# --- GRUP 1: KURU PİST SENARYOLARI ---
k1 = ctrl.Rule(islaklik['kuru'] & sicaklik['soguk'] & mesafe['kritik'], cikis['tam_guc'])
k2 = ctrl.Rule(islaklik['kuru'] & sicaklik['soguk'] & mesafe['orta'], cikis['hafif'])
k3 = ctrl.Rule(islaklik['kuru'] & sicaklik['soguk'] & mesafe['uzak'], cikis['pasif'])

k4 = ctrl.Rule(islaklik['kuru'] & sicaklik['ideal'] & mesafe['kritik'], cikis['orta'])
k5 = ctrl.Rule(islaklik['kuru'] & sicaklik['ideal'] & mesafe['orta'], cikis['pasif'])
k6 = ctrl.Rule(islaklik['kuru'] & sicaklik['ideal'] & mesafe['uzak'], cikis['pasif'])

k7 = ctrl.Rule(islaklik['kuru'] & sicaklik['asiri_isinmis'] & mesafe['kritik'], cikis['tam_guc'])
k8 = ctrl.Rule(islaklik['kuru'] & sicaklik['asiri_isinmis'] & mesafe['orta'], cikis['hafif'])
k9 = ctrl.Rule(islaklik['kuru'] & sicaklik['asiri_isinmis'] & mesafe['uzak'], cikis['pasif'])


# --- GRUP 2: NEMLİ PİST SENARYOLARI ---
k10 = ctrl.Rule(islaklik['nemli'] & sicaklik['soguk'] & mesafe['kritik'], cikis['tam_guc'])
k11 = ctrl.Rule(islaklik['nemli'] & sicaklik['soguk'] & mesafe['orta'], cikis['orta'])
k12 = ctrl.Rule(islaklik['nemli'] & sicaklik['soguk'] & mesafe['uzak'], cikis['hafif'])

k13 = ctrl.Rule(islaklik['nemli'] & sicaklik['ideal'] & mesafe['kritik'], cikis['tam_guc'])
k14 = ctrl.Rule(islaklik['nemli'] & sicaklik['ideal'] & mesafe['orta'], cikis['hafif'])
k15 = ctrl.Rule(islaklik['nemli'] & sicaklik['ideal'] & mesafe['uzak'], cikis['pasif'])

k16 = ctrl.Rule(islaklik['nemli'] & sicaklik['asiri_isinmis'] & mesafe['kritik'], cikis['tam_guc'])
k17 = ctrl.Rule(islaklik['nemli'] & sicaklik['asiri_isinmis'] & mesafe['orta'], cikis['orta'])
k18 = ctrl.Rule(islaklik['nemli'] & sicaklik['asiri_isinmis'] & mesafe['uzak'], cikis['hafif'])


# --- GRUP 3: ISLAK PİST SENARYOLARI (Yoğun Yağmur) ---
k19 = ctrl.Rule(islaklik['islak'] & sicaklik['soguk'] & mesafe['kritik'], cikis['tam_guc'])
k20 = ctrl.Rule(islaklik['islak'] & sicaklik['soguk'] & mesafe['orta'], cikis['tam_guc'])
k21 = ctrl.Rule(islaklik['islak'] & sicaklik['soguk'] & mesafe['uzak'], cikis['orta'])

k22 = ctrl.Rule(islaklik['islak'] & sicaklik['ideal'] & mesafe['kritik'], cikis['tam_guc'])
k23 = ctrl.Rule(islaklik['islak'] & sicaklik['ideal'] & mesafe['orta'], cikis['orta'])
k24 = ctrl.Rule(islaklik['islak'] & sicaklik['ideal'] & mesafe['uzak'], cikis['hafif'])

k25 = ctrl.Rule(islaklik['islak'] & sicaklik['asiri_isinmis'] & mesafe['kritik'], cikis['tam_guc'])
k26 = ctrl.Rule(islaklik['islak'] & sicaklik['asiri_isinmis'] & mesafe['orta'], cikis['tam_guc'])
k27 = ctrl.Rule(islaklik['islak'] & sicaklik['asiri_isinmis'] & mesafe['uzak'], cikis['orta'])


f1_kontrol_sistemi = ctrl.ControlSystem([
    k1, k2, k3, k4, k5, k6, k7, k8, k9,
    k10, k11, k12, k13, k14, k15, k16, k17, k18,
    k19, k20, k21, k22, k23, k24, k25, k26, k27
])

f1_simulasyon = ctrl.ControlSystemSimulation(f1_kontrol_sistemi)