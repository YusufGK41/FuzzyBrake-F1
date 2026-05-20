# 🏎️ STA — Smart Traction Assistant

## Bulanık Mantık Tabanlı F1 Akıllı Çekiş ve Viraj Destek Sistemi

STA (Smart Traction Assistant), Formula 1 araçları için geliştirilen bulanık mantık tabanlı bir otonom çekiş ve fren destek sistemidir. Sistem; pist koşulları, lastik sıcaklığı ve araçlar arası mesafe gibi kritik telemetri verilerini analiz ederek araca ne kadar müdahale edilmesi gerektiğini gerçek zamanlı olarak hesaplar.

Bu proje, klasik eşik tabanlı kontrol sistemlerinin yetersiz kaldığı belirsiz yarış koşullarını insan benzeri karar mekanizmasıyla modellemek amacıyla geliştirilmiştir.

---

# 🎯 Proje Amacı

Formula 1 gibi yüksek hızlı motor sporlarında:

- Ani yağmur geçişleri
- Lastik sıcaklığı kayıpları
- Düşük takip mesafesi
- Tutunma kaybı

gibi durumlar pilot kontrolünü zorlaştırmaktadır.

Bu sistem, bulanık mantık kullanarak söz konusu riskleri değerlendirir ve aracın:

- çekiş kontrolüne,
- motor torkuna,
- fren müdahalesine

otomatik olarak destek sağlar.

---

# ⚙️ Sistem Özeti

| Özellik              | Değer                      |
| -------------------- | -------------------------- |
| Giriş Değişkeni      | 3                          |
| Çıkış Değişkeni      | 1                          |
| Toplam Kural         | 27                         |
| Çıkarım Yöntemi      | Mamdani                    |
| Durulaştırma         | Centroid (Ağırlık Merkezi) |
| Üyelik Fonksiyonları | Trimf + Trapmf             |
| Arayüz               | Streamlit                  |
| Programlama Dili     | Python                     |

---

# 📥 Giriş Değişkenleri

| Değişken             | Dilsel Terimler             |
| -------------------- | --------------------------- |
| Pist Islaklığı       | Kuru, Nemli, Islak          |
| Lastik Sıcaklığı     | Soğuk, İdeal, Aşırı Isınmış |
| Öndeki Araç Mesafesi | Kritik, Orta, Uzak          |

---

# 📤 Çıkış Değişkeni

| Değişken       | Dilsel Terimler             |
| -------------- | --------------------------- |
| Müdahale Oranı | Pasif, Hafif, Orta, Tam Güç |

---

# 🧠 Bulanık Mantık Mimarisi

```text
┌──────────────────────┐
│      GİRİŞLER        │
│ Pist / Lastik / Gap  │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│   BULANIKLAŞTIRMA    │
│ trimf + trapmf       │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│    ÇIKARIM MOTORU    │
│ 27 Mamdani Kuralı    │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│    DURULAŞTIRMA      │
│ Centroid Metodu      │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│   MÜDAHALE ORANI     │
│      (% Çıkış)       │
└──────────────────────┘
```

---

# 🚀 Öne Çıkan Özellikler

- ✅ Gerçek zamanlı hesaplama
- ✅ 27 farklı bulanık mantık kuralı
- ✅ F1 temalı cyber arayüz
- ✅ Plotly destekli canlı telemetri göstergeleri
- ✅ Açıklanabilir Yapay Zeka (XAI) yaklaşımı
- ✅ Hazır yarış senaryoları
- ✅ Streamlit tabanlı interaktif kullanım

---

# 🏁 Test Senaryoları

Sistem farklı Formula 1 pist koşullarında test edilmiştir.

| Senaryo           | Müdahale Sonucu |
| ----------------- | --------------- |
| Silverstone       | Pasif           |
| Spa-Francorchamps | Orta Şiddet     |
| Nürburgring       | Güçlü           |
| Bahreyn           | Güçlü / Tam Güç |
| Monako Yağmuru    | Tam Güç         |

---

# 🛠️ Kullanılan Teknolojiler

| Teknoloji    | Amaç                          |
| ------------ | ----------------------------- |
| Python       | Ana geliştirme dili           |
| scikit-fuzzy | Bulanık mantık sistemi        |
| Streamlit    | Web arayüzü                   |
| NumPy        | Matematiksel işlemler         |
| Plotly       | Gauge ve telemetri grafikleri |
| Matplotlib   | Üyelik fonksiyonu grafikleri  |

---

# 📂 Proje Yapısı

```text
FuzzyBrake-F1/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── mantik_moturu.py
|
│
└── rapor/
    └── proje_raporu.md

```

---

# 🚀 Kurulum

## 1. Repoyu Klonlayın

```bash
git clone https://github.com/YusufGK41/FuzzyBrake-F1.git
cd FuzzyBrake-F1
```

---

## 2. Sanal Ortam Oluşturun

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### MacOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3. Gereksinimleri Kurun

```bash
pip install -r requirements.txt
```

---

## 4. Uygulamayı Başlatın

```bash
streamlit run app.py
```

---

# 📊 Sistem Mantığı

Sistem aşağıdaki mantıkla çalışmaktadır:

```text
IF Pist = Islak
AND Mesafe = Kritik
THEN Müdahale = Tam Güç
```

Örnek olarak pist ıslakken araçlar arası mesafe kritik seviyeye düşerse sistem maksimum çekiş/fren desteği uygular.

---

# 📚 Akademik Kaynaklar

1. Zadeh, L. A. — _Fuzzy Sets (1965)_
2. Ross, T. J. — _Fuzzy Logic with Engineering Applications_
3. Mamdani, E. H. — _Fuzzy Logic Controller Studies_
4. scikit-fuzzy Documentation
5. Streamlit Documentation

---

# 👨‍💻 Geliştirici

Bu proje, Bulanık Mantık dersi kapsamında Formula 1 telemetri sistemlerinden ilham alınarak geliştirilmiştir.
