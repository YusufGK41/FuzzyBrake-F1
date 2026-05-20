# Bulanık Mantık Tabanlı F1 Akıllı Çekiş ve Viraj Destek Sistemi (STA)

## İçindekiler

1. Giriş ve Problem Tanımı
2. Sistem Tasarımı
3. Uygulamanın Detayları
4. Test Sonuçları ve Analiz
5. Sonuç ve Değerlendirme
6. Kaynakça

---

## 1. Giriş ve Problem Tanımı

Günümüz motor sporlarında ve özellikle Formula 1 yarışlarında araçlar, 1000 beygiri aşan güç üniteleriyle ekstrem pist koşullarında mücadele etmektedir. Pilotların büyük çoğunluğu, ani değişen zemin nemi veya lastik sıcaklığı düşüşlerinde aracın limitlerini saliseler içinde kaybedebilmektedir.

Yarış dinamiklerini etkileyen faktörler (pist ıslaklığı, lastik çalışma sıcaklığı, takip mesafesi) kesin eşik değerlerle çalışmaz; "zemin biraz nemli", "lastik sınırda ısınıyor" gibi belirsiz ve doğrusal olmayan geçişlere sahiptir. Bu belirsizlik, geleneksel eşik tabanlı (0 veya 1) kontrol sistemleriyle modellenemez. Zadeh'in (1965) bulanık küme teorisi, elemanların bir kümeye belirli bir dereceyle ait olmasına olanak tanıyarak bu geçişlerin matematiksel modellemesini mümkün kılmaktadır.

Bu projenin amacı, söz konusu üç kritik telemetri verisini bulanık mantık çerçevesinde işleyerek aracın çekiş (traction) ve fren sistemine yüzde kaç oranında otonom müdahale edileceğini hesaplayan interaktif bir Akıllı Çekiş Asistanı (STA) geliştirmektir.

---

## 2. Sistem Tasarımı

### 2.1 Bulanık Mantık Mimarisi

Sistem, klasik Mamdani bulanık mantık mimarisinin dört aşamasını izlemektedir:

```text
┌──────────────────────┐    ┌────────────────────┐    ┌──────────────────┐    ┌───────────────┐
│      GİRİŞLER        │ →  │  BULANIKLAŞTIRMA   │ →  │  ÇIKARIM MOTORU  │ →  │  DURULAŞTIRMA │
│  3 sayısal değer     │    │  Üyelik fonks.     │    │   27 Kural       │    │   Centroid    │
│                      │    │  trimf + trapmf    │    │   Mamdani (min)  │    │               │
└──────────────────────┘    └────────────────────┘    └──────────────────┘    └───────────────┘
                                                                                      │
                                                                                      ▼
                                                                             ┌───────────────┐
                                                                             │     ÇIKIŞ     │
                                                                             │  Müdahale %   │
                                                                             └───────────────┘
```

| Parametre           | Değer                                                     |
| ------------------- | --------------------------------------------------------- |
| Giriş değişkeni     | 3 (Pist Islaklığı, Lastik Sıcaklığı, Öndeki Araca Mesafe) |
| Çıkış değişkeni     | 1 (Otonom Çekiş / Fren Müdahale Oranı)                    |
| Toplam dilsel terim | 13 (9 giriş + 4 çıkış)                                    |
| Kural sayısı        | 27                                                        |
| Çıkarım yöntemi     | Mamdani (min-maks)                                        |
| Durulaştırma        | Centroid (Ağırlık Merkezi)                                |
| Üyelik fonksiyonu   | Üçgen (trimf) + Yamuk (trapmf)                            |

---

## 2.2 Giriş Değişkenleri

| Değişken            | Evren     | Dilsel Terimler             | Üyelik Fonksiyonu Parametreleri                                 |
| ------------------- | --------- | --------------------------- | --------------------------------------------------------------- |
| Pist Islaklık Oranı | 0–100 %   | Kuru, Nemli, Islak          | trapmf[0,0,10,20], trimf[10,30,60], trapmf[40,70,100,100]       |
| Lastik Sıcaklığı    | 40–160 °C | Soğuk, İdeal, Aşırı Isınmış | trapmf[40,40,70,85], trimf[75,100,115], trapmf[110,130,160,160] |
| Öndeki Mesafe       | 0–200 m   | Kritik, Orta, Uzak          | trapmf[0,0,20,40], trimf[30,60,90], trapmf[70,120,200,200]      |

Uç noktalarda kararlılığı sağlamak için Yamuk (`trapmf`), geçişlerin esnek olması gereken orta bölgelerde ise Üçgen (`trimf`) üyelik fonksiyonları hibrit olarak kullanılmıştır.

---

## 2.3 Çıkış Değişkenleri

| Değişken       | Evren   | Dilsel Terimler             | Üyelik Fonksiyonu Parametreleri                                            |
| -------------- | ------- | --------------------------- | -------------------------------------------------------------------------- |
| Müdahale Oranı | 0–100 % | Pasif, Hafif, Orta, Tam Güç | trapmf[0,0,15,30], trimf[20,40,60], trimf[50,70,90], trapmf[80,95,100,100] |

---

## 2.4 Kural Tabanı

Sistem 27 adet Mamdani IF-THEN kuralı içermektedir. Kurallar, zemin koşullarına göre üç ana gruba ayrılmıştır:

| Bölge      | Kural Sayısı | Açıklama                                                | Örnek                                                 |
| ---------- | ------------ | ------------------------------------------------------- | ----------------------------------------------------- |
| Kuru Pist  | 9            | Zemin kuru iken lastik ve mesafe kombinasyonları        | IF Pist=Kuru AND Mesafe=Uzak THEN Müdahale=Pasif      |
| Nemli Pist | 9            | Tutunmanın zorlaştığı geçiş durumu kombinasyonları      | IF Pist=Nemli AND Lastik=Soğuk THEN Müdahale=Orta     |
| Islak Pist | 9            | Yüksek kayma riskinin olduğu acil durum kombinasyonları | IF Pist=Islak AND Mesafe=Kritik THEN Müdahale=Tam Güç |

---

## 2.5 Durulaştırma

Nihai müdahale oranını belirlemek için Centroid (ağırlık merkezi) yöntemi kullanılmaktadır:

```math
z* = ∫ z · μ(z) dz / ∫ μ(z) dz
```

---

# 3. Uygulamanın Detayları

## 3.1 Kullanılan Teknolojiler

| Teknoloji    | Kullanım Alanı                                                      |
| ------------ | ------------------------------------------------------------------- |
| Python 3.x   | Ana programlama dili                                                |
| scikit-fuzzy | Bulanık mantık motoru (Antecedent, Consequent, Rule, ControlSystem) |
| Streamlit    | İnteraktif web tabanlı kullanıcı arayüzü                            |
| NumPy        | Sayısal hesaplamalar ve evren dizileri                              |
| Matplotlib   | Üyelik fonksiyonu ve durulaştırma grafikleri                        |
| Plotly       | Canlı telemetri kadranı (Gauge Chart)                               |

---

## 3.2 Proje Yapısı

| Dosya              | Açıklama                                                               |
| ------------------ | ---------------------------------------------------------------------- |
| `app.py`           | Streamlit arayüzü, bulanık mantık motoru, kural tanımları ve grafikler |
| `requirements.txt` | Projenin çalışması için gereken Python bağımlılıkları listesi          |
| `.gitignore`       | GitHub'a yüklenmeyecek sistem ve önbellek dosyaları                    |
| `README.md`        | Projenin GitHub vitrini ve kurulum talimatları                         |
| `rapor/`           | Markdown (`.md`) formatındaki proje raporları                          |
| `mantik_motoru.py` | Projenin çalışmasındaki yatan mantık kuramları                         |

---

## 3.3 Arayüz Bileşenleri

- **Pit Wall Kontrolleri (Sidebar):** 3 slider ile telemetri ayarı ve 5 hazır F1 test senaryosu.
- **Genel Durum Analizi:** Girdilerin anlık durumunu gösteren renk kodlu (Yeşil/Sarı/Kırmızı) kokpit paneli.
- **Canlı Kadran (Gauge):** Plotly ile tasarlanmış, aktif müdahale seviyesini gösteren F1 hız göstergesi.
- **Grafiksel İzdüşümler:** Giriş ve çıkış değişkenlerinin anlık üyelik fonksiyonu kesişim noktaları.
- **Aktif Kurallar Menüsü:** Arka planda ateşlenen kuralları listeleyen dinamik genişletilebilir modül.

---

## 3.4 Öne Çıkan Özellikler

| Özellik            | Açıklama                                                                                         |
| ------------------ | ------------------------------------------------------------------------------------------------ |
| Anlık Hesaplama    | Slider her değiştiğinde çekiş kontrol kararı milisaniyeler içinde güncellenir.                   |
| F1 Cyber Tasarımı  | Arayüz tamamen karanlık tema, "Rajdhani" fontu ve neon kırmızı CSS ile giydirilmiştir.           |
| Aktif Kural Takibi | Hangi kuralın sistemi ne yönde tetiklediği XAI (Açıklanabilir Yapay Zeka) mantığıyla listelenir. |
| Hazır Senaryolar   | Monako, Silverstone gibi 5 ünlü F1 yarış senaryosu tek tıkla simüle edilebilir.                  |

---

# 4. Test Sonuçları ve Analiz

Sistem ekstrem yol ve araç koşullarını barındıran 5 ünlü pist senaryosu ile test edilmiştir:

| Senaryo                      | Islaklık (%) | Sıcaklık (°C) | Mesafe (m) | Müdahale (%) | Çıktı Etiketi |
| ---------------------------- | ------------ | ------------- | ---------- | ------------ | ------------- |
| Silverstone (Tam Performans) | 5            | 100           | 120        | 11.86        | Pasif         |
| Spa-Francorchamps (Değişken) | 35           | 125           | 40         | 46.53        | Orta Şiddet   |
| Nürburgring (Soğuk/Nemli)    | 25           | 50            | 60         | 70.00        | Güçlü         |
| Bahreyn (Çöl/Lastik Yanması) | 0            | 150           | 30         | 78.50        | Tam Güç/Güçlü |
| Monako Yağmuru (Kaos)        | 90           | 75            | 15         | 92.22        | Tam Güç       |

### Değerlendirme

- İdeal hava ve mesafe koşullarında sistem performansı kısıtlamayarak kontrolü pilota bırakmaktadır (Örn: Silverstone).
- Mesafe azaldıkça veya zemin ıslaklığı arttıkça sistemin motor torkuna müdahalesi monoton biçimde artmaktadır.
- "Pasif" (%11) ile "Tam Güç" (%92) arasında çok net bir ayrım gücü mevcuttur.

---

# 5. Sonuç ve Değerlendirme

Bu projede 3 giriş, 1 çıkış değişkenli ve 27 kurallı bir Mamdani bulanık çıkarım sistemi başarıyla tasarlanmış ve Streamlit tabanlı F1 Pit Wall arayüzüyle uygulanmıştır. Sistem, araç dinamiklerinin belirsiz doğasını bulanık mantık ile etkili biçimde modelleyebilmekte ve otonom güvenlik müdahaleleri üretebilmektedir.

## Güçlü Yönler

- Çok düşük işlem gücü ile çalışma
- Kuralların şeffaflığı ve izlenebilirliği
- Görsel arayüzün endüstri standartlarında olması

## Sınırlılıklar ve Gelecek Çalışmalar

- Sistem 27 kurala mutlak bağımlıdır.
- Kendi kendine öğrenme yeteneği (adaptasyon) bulunmamaktadır.
- Gelecek çalışmalarda, pistteki lastik bileşiği (Sert/Yumuşak) veya fren aşınması gibi ek telemetri verileri sisteme entegre edilebilir.

---

# 6. Kaynakça

1. Zadeh, L. A. (1965). _"Fuzzy Sets."_ Information and Control, 8(3), 338-353.
2. Ross, T. J. (2010). _Fuzzy Logic with Engineering Applications._ John Wiley & Sons.
3. Mamdani, E. H. & Assilian, S. (1975). _"An experiment in linguistic synthesis with a fuzzy logic controller."_ International Journal of Man-Machine Studies, 7(1), 1-13.
4. Warner, J. (2020). _Scikit-fuzzy Documentation._
5. Streamlit Team (2026). _Streamlit Open-Source Web Application Framework._
