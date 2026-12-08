# Radyoloji Bilgi Yarışması

A'dan Z'ye radyoloji terimleri üzerine günlük quiz oyunu (Android).

## Klasörler

- `web/index.html` — oyunun kendisi (uygulamanın içinde açılır)
- `sets/` — günlük soru setleri. `index.json` set listesini tutar, her gün `YYYY-MM-DD.json` eklenir
- `android/` — oyunu açan Android uygulaması
- `.github/workflows/apk.yml` — `web/` ya da `android/` değişince APK'yı GitHub'da derleyip **Releases** bölümüne koyar

## Nasıl çalışır

- Uygulama açılınca, içinde gelen setleri ve bu depodaki `sets/` klasörünü okur (depo **herkese açık** olmalı).
- Yeni bir set için APK'yı yeniden kurmak gerekmez. Uygulamada **Yenile**'ye basmak yeterli.
- Puanlar, rekorlar ve "yayına ekle" işaretleri telefonda saklanır.

## APK'yı kurmak

1. Telefonda bu deponun **Releases** sayfasını aç ve en son `RadyolojiAZ.apk` dosyasını indir.
2. Bilinmeyen kaynaktan kuruluma izin ver ve dosyayı kur.
3. Sonraki sürümler aynı imzayla gelir, eski sürümün üzerine kurulur.

## İmza anahtarı

Anahtar depoda tutulmaz. Derleme için deponun **Settings → Secrets and variables → Actions** bölümünde iki sır tanımlı olmalı:

- `KEYSTORE_BASE64`: anahtar dosyasının base64 hâli
- `KEYSTORE_PASSWORD`: anahtar şifresi

Anahtar dosyasının yedeği sahibinde durur. Kaybolursa sonraki sürümler eskisinin üzerine kurulamaz.

## Skor tablosu (Firebase)

- `web/config.js` içine Firebase web uygulamasının `apiKey` ve `projectId` değerleri yazılır (gizli değildir). İstenirse GitHub deposunda **Settings → Secrets and variables → Actions → Variables** altında `FIREBASE_API_KEY` ve `FIREBASE_PROJECT_ID` tanımlanabilir; derleme bunları kullanır.
- Güvenlik kuralları: `firebase/firestore.rules` (Firebase konsolunda Firestore → Kurallar sekmesine yapıştırılır).
- Gizlilik politikası: `PRIVACY.md`

## Play Store

Her derleme, Releases sayfasına hem `RadyolojiAZ.apk` (doğrudan kurulum) hem de `RadyolojiBilgiYarismasi.aab` (Play Console yüklemesi) koyar. Mağaza görselleri ve metinleri `store/` klasöründedir.
