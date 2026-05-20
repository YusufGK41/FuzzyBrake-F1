import streamlit as st
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt
import plotly.graph_objects as go

st.set_page_config(page_title="STA - Smart Traction Assistant", layout="wide")

st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@500;700&display=swap');

    /* Global Font Boyutu ve Aile ayarı */
    html, body, [class*="css"], .stMarkdown p, .stSelectbox, .stSlider {
        font-size: 13px !important;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }

    /* Başlıklar ve Vurgular için F1 Telemetri Fontu (Rajdhani) */
    h1, h2, h3, h4, .telemetri-kutusu h4, .telemetri-kutusu b {
        font-family: 'Rajdhani', sans-serif !important;
        letter-spacing: 0.5px;
    }

    /* Ana Arka Plan Karo Siyah */
    .stApp {
        background-color: #111116; 
        color: #ffffff;
    }
    
    /* Ekran boşluklarını daraltarak alan kazanma */
    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 0.5rem !important;
        padding-left: 1.5rem !important;
        padding-right: 1.5rem !important;
        max-width: 98% !important;
    }

    /* Sol Menü (Sidebar) */
    [data-testid="stSidebar"] {
        background-color: #171720;
        border-right: 2px solid #e10600;
        min-width: 260px !important;
        max-width: 260px !important;
        box-shadow: 2px 0px 15px rgba(225, 6, 0, 0.1); 
    }
    
    [data-testid="stSidebar"] .stWidgetFormView {
        padding: 5px !important;
    }
    
    /* Başlık Boyutlarını Kompakt Hale Getirme */
    h1 { font-size: 24px !important; color: #e10600 !important; text-transform: uppercase; margin-top: 0px; margin-bottom: 4px; text-shadow: 0px 0px 8px rgba(225,6,0,0.4);}
    h2 { font-size: 18px !important; color: #e10600 !important; text-transform: uppercase; margin-top: 5px; margin-bottom: 4px;}
    h3 { font-size: 14px !important; color: #e10600 !important; text-transform: uppercase; margin-top: 5px; margin-bottom: 4px;}

    /* Slider Etiket Yazılarını Küçültme */
    .stSlider div[data-testid="stWidgetLabel"] p {
        font-size: 12px !important;
        font-weight: bold !important;
        margin-bottom: 0px !important;
    }
    
    /* Test Butonu Tasarımı */
    .stButton>button {
        background-color: #171720; 
        color: #ffffff !important; 
        font-weight: bold;
        font-size: 15px;
        border-radius: 6px;
        border: 2px solid #e10600; 
        width: 100%;
        padding: 8px 0px;
        transition: all 0.3s ease;
        box-shadow: 0px 0px 12px rgba(225, 6, 0, 0.3); 
    }
    .stButton>button:hover {
        background-color: #e10600; 
        color: #ffffff !important;
        border: 2px solid #e10600;
        box-shadow: 0px 0px 20px rgba(225, 6, 0, 0.6); 
    }
    
    .telemetri-kutusu {
        background-color: #171720;
        padding: 12px; 
        border-radius: 8px;
        border-left: 4px solid #e10600;
        margin-top: 2px;
        font-size: 12px;
        line-height: 1.4;
        box-shadow: 0px 4px 15px rgba(225, 6, 0, 0.15); 
        border: 1px solid rgba(225, 6, 0, 0.2);
    }
    .telemetri-kutusu p { margin-bottom: 4px !important; }
    
    /* Durum Renkleri */
    .status-ok { color: #00ff00; font-weight: bold; text-shadow: 0px 0px 5px rgba(0,255,0,0.3); }
    .status-warn { color: #ffaa00; font-weight: bold; text-shadow: 0px 0px 5px rgba(255,170,0,0.3); }
    .status-crit { color: #ff0000; font-weight: bold; text-shadow: 0px 0px 5px rgba(255,0,0,0.4); }
    </style>
""", unsafe_allow_html=True)

@st.cache_resource
def fuzzy_sistem_kur():
    islaklik = ctrl.Antecedent(np.arange(0, 101, 1), 'pist_islakligi')
    sicaklik = ctrl.Antecedent(np.arange(40, 161, 1), 'lastik_sicakligi')
    mesafe = ctrl.Antecedent(np.arange(0, 201, 1), 'mesafe')
    cikis = ctrl.Consequent(np.arange(0, 101, 1), 'mudahale_orani')

    islaklik['kuru'] = fuzz.trapmf(islaklik.universe, [0, 0, 10, 20])
    islaklik['nemli'] = fuzz.trimf(islaklik.universe, [10, 30, 60])
    islaklik['islak'] = fuzz.trapmf(islaklik.universe, [40, 70, 100, 100])

    sicaklik['soguk'] = fuzz.trapmf(sicaklik.universe, [40, 40, 70, 85])
    sicaklik['ideal'] = fuzz.trimf(sicaklik.universe, [75, 100, 115])
    sicaklik['asiri_isinmis'] = fuzz.trapmf(sicaklik.universe, [110, 130, 160, 160])

    mesafe['kritik'] = fuzz.trapmf(mesafe.universe, [0, 0, 20, 40])
    mesafe['orta'] = fuzz.trimf(mesafe.universe, [30, 60, 90])
    mesafe['uzak'] = fuzz.trapmf(mesafe.universe, [70, 120, 200, 200])

    cikis['pasif'] = fuzz.trapmf(cikis.universe, [0, 0, 15, 30])
    cikis['hafif'] = fuzz.trimf(cikis.universe, [20, 40, 60])
    cikis['orta'] = fuzz.trimf(cikis.universe, [50, 70, 90])
    cikis['tam_guc'] = fuzz.trapmf(cikis.universe, [80, 95, 100, 100])

    # KURU PİST
    k1 = ctrl.Rule(islaklik['kuru'] & sicaklik['soguk'] & mesafe['kritik'], cikis['tam_guc'])
    k2 = ctrl.Rule(islaklik['kuru'] & sicaklik['soguk'] & mesafe['orta'], cikis['hafif'])
    k3 = ctrl.Rule(islaklik['kuru'] & sicaklik['soguk'] & mesafe['uzak'], cikis['pasif'])
    k4 = ctrl.Rule(islaklik['kuru'] & sicaklik['ideal'] & mesafe['kritik'], cikis['orta'])
    k5 = ctrl.Rule(islaklik['kuru'] & sicaklik['ideal'] & mesafe['orta'], cikis['pasif'])
    k6 = ctrl.Rule(islaklik['kuru'] & sicaklik['ideal'] & mesafe['uzak'], cikis['pasif'])
    k7 = ctrl.Rule(islaklik['kuru'] & sicaklik['asiri_isinmis'] & mesafe['kritik'], cikis['tam_guc'])
    k8 = ctrl.Rule(islaklik['kuru'] & sicaklik['asiri_isinmis'] & mesafe['orta'], cikis['hafif'])
    k9 = ctrl.Rule(islaklik['kuru'] & sicaklik['asiri_isinmis'] & mesafe['uzak'], cikis['pasif'])

    # NEMLİ PİST
    k10 = ctrl.Rule(islaklik['nemli'] & sicaklik['soguk'] & mesafe['kritik'], cikis['tam_guc'])
    k11 = ctrl.Rule(islaklik['nemli'] & sicaklik['soguk'] & mesafe['orta'], cikis['orta'])
    k12 = ctrl.Rule(islaklik['nemli'] & sicaklik['soguk'] & mesafe['uzak'], cikis['hafif'])
    k13 = ctrl.Rule(islaklik['nemli'] & sicaklik['ideal'] & mesafe['kritik'], cikis['tam_guc'])
    k14 = ctrl.Rule(islaklik['nemli'] & sicaklik['ideal'] & mesafe['orta'], cikis['hafif'])
    k15 = ctrl.Rule(islaklik['nemli'] & sicaklik['ideal'] & mesafe['uzak'], cikis['pasif'])
    k16 = ctrl.Rule(islaklik['nemli'] & sicaklik['asiri_isinmis'] & mesafe['kritik'], cikis['tam_guc'])
    k17 = ctrl.Rule(islaklik['nemli'] & sicaklik['asiri_isinmis'] & mesafe['orta'], cikis['orta'])
    k18 = ctrl.Rule(islaklik['nemli'] & sicaklik['asiri_isinmis'] & mesafe['uzak'], cikis['hafif'])

    # ISLAK PİST
    k19 = ctrl.Rule(islaklik['islak'] & sicaklik['soguk'] & mesafe['kritik'], cikis['tam_guc'])
    k20 = ctrl.Rule(islaklik['islak'] & sicaklik['soguk'] & mesafe['orta'], cikis['tam_guc'])
    k21 = ctrl.Rule(islaklik['islak'] & sicaklik['soguk'] & mesafe['uzak'], cikis['orta'])
    k22 = ctrl.Rule(islaklik['islak'] & sicaklik['ideal'] & mesafe['kritik'], cikis['tam_guc'])
    k23 = ctrl.Rule(islaklik['islak'] & sicaklik['ideal'] & mesafe['orta'], cikis['orta'])
    k24 = ctrl.Rule(islaklik['islak'] & sicaklik['ideal'] & mesafe['uzak'], cikis['hafif'])
    k25 = ctrl.Rule(islaklik['islak'] & sicaklik['asiri_isinmis'] & mesafe['kritik'], cikis['tam_guc'])
    k26 = ctrl.Rule(islaklik['islak'] & sicaklik['asiri_isinmis'] & mesafe['orta'], cikis['tam_guc'])
    k27 = ctrl.Rule(islaklik['islak'] & sicaklik['asiri_isinmis'] & mesafe['uzak'], cikis['orta'])

    kontrol_sistemi = ctrl.ControlSystem([
        k1, k2, k3, k4, k5, k6, k7, k8, k9,
        k10, k11, k12, k13, k14, k15, k16, k17, k18,
        k19, k20, k21, k22, k23, k24, k25, k26, k27
    ])
    simulasyon = ctrl.ControlSystemSimulation(kontrol_sistemi)
    return simulasyon, islaklik, sicaklik, mesafe, cikis

simulasyon, islaklik_var, sicaklik_var, mesafe_var, cikis_var = fuzzy_sistem_kur()

# --- 3. SOL TARAF (SIDEBAR) KONTROLLERİ ---
with st.sidebar:
    st.header("🏎️ Pit Wall Kontrolleri")
    st.markdown("Telemetri girdilerini buradan değiştirebilirsiniz.")
    
    senaryo = st.selectbox("Hızlı Senaryo Yükle:", [
        "Manuel Ayar", 
        "Silverstone Kuru (Tam Gaz)", 
        "Monako Yağmuru (Kaos)", 
        "Spa (Değişken Zemin)",
        "Bahreyn Çöl Sıcağı (Lastik Yanması)", 
        "Nürburgring (Soğuk ve Nemli)"
    ])
    
    def_islak, def_sicak, def_mesafe = 0, 100, 150
    if senaryo == "Silverstone Kuru (Tam Gaz)":
        def_islak, def_sicak, def_mesafe = 5, 100, 120
    elif senaryo == "Monako Yağmuru (Kaos)":
        def_islak, def_sicak, def_mesafe = 90, 75, 15
    elif senaryo == "Spa (Değişken Zemin)":
        def_islak, def_sicak, def_mesafe = 35, 125, 40
    elif senaryo == "Bahreyn Çöl Sıcağı (Lastik Yanması)":
        def_islak, def_sicak, def_mesafe = 0, 150, 30
    elif senaryo == "Nürburgring (Soğuk ve Nemli)":
        def_islak, def_sicak, def_mesafe = 25, 50, 60

    val_islak = st.slider("Pist Islaklık Oranı (%)", 0, 100, def_islak)
    val_sicak = st.slider("Lastik Sıcaklığı (°C)", 40, 160, def_sicak)
    val_mesafe = st.slider("Öndeki Araca Mesafe (m)", 0, 200, def_mesafe)
    
    st.markdown("---")
    hesapla_btn = st.button("🏁 TELEMETRİYİ TEST ET")

# --- 4. SAĞ TARAF (ANA EKRAN ODASI) ---
st.title("📊 F1 Canlı Telemetri ve Çekiş Kontrol Paneli")

if not hesapla_btn:
    st.info("📡 Pit duvarı bağlantısı kuruldu. Canlı simülasyonu ve grafik analizlerini başlatmak için soldaki 'TELEMETRİYİ TEST ET' butonuna basınız.")
else:
    simulasyon.input['pist_islakligi'] = val_islak
    simulasyon.input['lastik_sicakligi'] = val_sicak
    simulasyon.input['mesafe'] = val_mesafe
    simulasyon.compute()
    sonuc = simulasyon.output['mudahale_orani']

    # ÜST KISIM: Yan yana Özet Rapor ve Kadran Göstergesi
    col_ozet, col_kadran = st.columns([1, 1])
    
    with col_ozet:
        st.subheader("📋 Genel Telemetri Durum Analizi")
        
        islak_durum = "KURU ZEMİN" if val_islak < 20 else ("NEMLİ ZEMİN" if val_islak < 60 else "YOĞUN YAĞIŞ/ISLAK")
        islak_cls = "status-ok" if val_islak < 20 else ("status-warn" if val_islak < 60 else "status-crit")
        
        sicak_durum = "SOĞUK LASTİK" if val_sicak < 85 else ("İDEAL SICAKLIK" if val_sicak < 115 else "AŞIRI ISINMIŞ (OVERHEAT)")
        sicak_cls = "status-warn" if val_sicak < 85 else ("status-ok" if val_sicak < 115 else "status-crit")
        
        mesafe_durum = "TEHLİKELİ / KRİTİK" if val_mesafe < 40 else ("GÜVENLİ TAKİP" if val_mesafe < 90 else "AÇIK PİST / UZAK")
        mesafe_cls = "status-crit" if val_mesafe < 40 else ("status-ok" if val_mesafe < 90 else "status-ok")

        st.markdown(f"""
        <div class="telemetri-kutusu">
            <p>🏎️ <b>Pist Durumu:</b> <span class="{islak_cls}">{islak_durum}</span> (%{val_islak})</p>
            <p>🔥 <b>Lastik Rejimi:</b> <span class="{sicak_cls}">{sicak_durum}</span> ({val_sicak}°C)</p>
            <p>📏 <b>Aşırı Yakınlık/Mesafe:</b> <span class="{mesafe_cls}">{mesafe_durum}</span> ({val_mesafe}m)</p>
            <hr style="border-color:#555;">
            <h4 style='color:white !important; margin:0;'>🤖 BULANIK KONTROLCÜ KARARI:</h4>
            <p style='font-size:16px; margin-top:5px;'>Sistem otonom olarak araca <b>%{sonuc:.2f}</b> oranında çekiş/fren müdahalesi yapılmasına karar vermiştir.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 🧠 Sistem Analizi ve Uzman Yorumu")
        
        if sonuc < 30:
            st.success("Yol tutuşu ve mesafe güvenli seviyede. Sistem otonom müdahaleyi minimumda tutarak araç kontrolünü tamamen pilota bırakıyor. Maksimum performans için uygun koşullar.")
        elif sonuc < 70:
            st.warning("Değişken pist koşulları veya azalan takip mesafesi tespit edildi. Sistem, olası bir çekiş kaybını (spin) veya teması önlemek için motora tork kısıtlaması uyguluyor ve frenlere hazırlık sinyali gönderiyor.")
        else:
            st.error("KRİTİK UYARI! Yetersiz yol tutuşu ve tehlikeli yakınlaşma. Sistem çarpışmayı veya yoldan çıkmayı engellemek için acil durum protokolünü devreye soktu: Tam güç otonom frenleme ve maksimum tork kesintisi uygulanıyor.")
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        p_kuru = fuzz.interp_membership(islaklik_var.universe, islaklik_var['kuru'].mf, val_islak)
        p_nemli = fuzz.interp_membership(islaklik_var.universe, islaklik_var['nemli'].mf, val_islak)
        p_islak = fuzz.interp_membership(islaklik_var.universe, islaklik_var['islak'].mf, val_islak)
        
        t_soguk = fuzz.interp_membership(sicaklik_var.universe, sicaklik_var['soguk'].mf, val_sicak)
        t_ideal = fuzz.interp_membership(sicaklik_var.universe, sicaklik_var['ideal'].mf, val_sicak)
        t_asiri = fuzz.interp_membership(sicaklik_var.universe, sicaklik_var['asiri_isinmis'].mf, val_sicak)
        
        m_kritik = fuzz.interp_membership(mesafe_var.universe, mesafe_var['kritik'].mf, val_mesafe)
        m_orta = fuzz.interp_membership(mesafe_var.universe, mesafe_var['orta'].mf, val_mesafe)
        m_uzak = fuzz.interp_membership(mesafe_var.universe, mesafe_var['uzak'].mf, val_mesafe)
        
        aktif_p = [t for t, v in [("Kuru", p_kuru), ("Nemli", p_nemli), ("Islak", p_islak)] if v > 0]
        aktif_t = [t for t, v in [("Soğuk", t_soguk), ("İdeal", t_ideal), ("Aşırı Isınmış", t_asiri)] if v > 0]
        aktif_m = [t for t, v in [("Kritik", m_kritik), ("Orta", m_orta), ("Uzak", m_uzak)] if v > 0]
        
        kurallar_metni = ""
        sayac = 1
        for p in aktif_p:
            for t in aktif_t:
                for m in aktif_m:
                    cik_tahmin = "Tam Güç" if "Kritik" in m or "Islak" in p else ("Pasif" if "Uzak" in m and "Kuru" in p else "Hafif / Orta")
                    kurallar_metni += f"**Kural {sayac}:** EĞER Pist: *{p}* VE Lastik: *{t}* VE Mesafe: *{m}* İSE Müdahale: *{cik_tahmin}* <br>"
                    sayac += 1
                    
        with st.expander("🔍 Anlık Tetiklenen Aktif Kuralları Listele", expanded=False):
            st.markdown(kurallar_metni, unsafe_allow_html=True)
        
    with col_kadran:
        st.markdown("<h4 style='text-align: center; color: #ffffff; margin-bottom: -10px;'>🎯 AKTİF MÜDAHALE SEVİYESİ (%)</h4>", unsafe_allow_html=True)
        
        fig_gauge = go.Figure(go.Indicator(
            mode = "gauge+number",
            value = sonuc,
            number = {'font': {'size': 32}, 'valueformat': '.1f', 'suffix': "%"}, 
            domain = {'x': [0, 1], 'y': [0, 1]},
            gauge = {
                'axis': {
                    'range': [None, 100], 
                    'tickwidth': 1, 
                    'tickcolor': "white",
                    'tickvals': [0, 30, 70, 100] 
                },
                'bar': {'color': "white", 'thickness': 0.25}, 
                'steps': [
                    {'range': [0, 30], 'color': "green"},
                    {'range': [30, 70], 'color': "orange"},
                    {'range': [70, 100], 'color': "red"}],
            }))
        fig_gauge.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", 
            font={'color': "white"}, 
            height=200, 
            margin=dict(l=30, r=30, t=20, b=10)
        )
        st.plotly_chart(fig_gauge, use_container_width=True)

    # ORTA KISIM: Yan Yana 3 Girdi Grafiği (Izgara Yapısı)
    st.divider()
    st.subheader("📈 Girdi Değişkenleri Üyelik Aktivasyonları")
    
    col_g1, col_g2, col_g3 = st.columns(3)
    plt.style.use('default')

    with col_g1:
        fig1, ax1 = plt.subplots(figsize=(4.5, 2.5)) 
        ax1.plot(islaklik_var.universe, islaklik_var['kuru'].mf, 'b', label='Kuru')
        ax1.plot(islaklik_var.universe, islaklik_var['nemli'].mf, 'g', label='Nemli')
        ax1.plot(islaklik_var.universe, islaklik_var['islak'].mf, 'r', label='Islak')
        ax1.axvline(x=val_islak, color='#e10600', linestyle='--', linewidth=2)
        ax1.set_title("Pist Islaklığı", color='#e10600', fontsize=10)
        ax1.legend(prop={'size': 8})
        st.pyplot(fig1) 
        plt.close(fig1)

    with col_g2:
        fig2, ax2 = plt.subplots(figsize=(4.5, 2.5))
        ax2.plot(sicaklik_var.universe, sicaklik_var['soguk'].mf, 'b', label='Soğuk')
        ax2.plot(sicaklik_var.universe, sicaklik_var['ideal'].mf, 'g', label='İdeal')
        ax2.plot(sicaklik_var.universe, sicaklik_var['asiri_isinmis'].mf, 'r', label='Aşırı Isınmış')
        ax2.axvline(x=val_sicak, color='#e10600', linestyle='--', linewidth=2)
        ax2.set_title("Lastik Sıcaklığı", color='#e10600', fontsize=10)
        ax2.legend(prop={'size': 8})
        st.pyplot(fig2) 
        plt.close(fig2)

    with col_g3:
        fig3, ax3 = plt.subplots(figsize=(4.5, 2.5))
        ax3.plot(mesafe_var.universe, mesafe_var['kritik'].mf, 'r', label='Kritik')
        ax3.plot(mesafe_var.universe, mesafe_var['orta'].mf, 'g', label='Orta')
        ax3.plot(mesafe_var.universe, mesafe_var['uzak'].mf, 'b', label='Uzak')
        ax3.axvline(x=val_mesafe, color='#e10600', linestyle='--', linewidth=2)
        ax3.set_title("Mesafe", color='#e10600', fontsize=10)
        ax3.legend(prop={'size': 8})
        st.pyplot(fig3) 
        plt.close(fig3)

    # ALT KISIM: Büyük Durulaştırma Çıktı Grafiği
    st.divider()
    st.subheader("🎯 Durulaştırma (Çıktı) Grafiği ve Ağırlık Merkezi")
    
    fig_out, ax_out = plt.subplots(figsize=(12, 2.5)) 
    ax_out.plot(cikis_var.universe, cikis_var['pasif'].mf, 'b', linestyle=':', label='Pasif')
    ax_out.plot(cikis_var.universe, cikis_var['hafif'].mf, 'g', linestyle=':', label='Hafif')
    ax_out.plot(cikis_var.universe, cikis_var['orta'].mf, 'orange', linestyle=':', label='Orta')
    ax_out.plot(cikis_var.universe, cikis_var['tam_guc'].mf, 'r', linestyle=':', label='Tam Güç')
    
    ax_out.axvline(x=sonuc, color='#e10600', linestyle='-', linewidth=3, label=f'Nihai Karar: %{sonuc:.2f}')
    ax_out.set_title("Sistem Çıkış Kümesi ve Centroid İzdüşümü", fontsize=11)
    ax_out.legend(prop={'size': 9})
    
    st.pyplot(fig_out, use_container_width=True)
    plt.close(fig_out)