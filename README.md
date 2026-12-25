# Uzak Kol

PS4 ve PS5 için Android uzaktan oynatma uygulaması. Açık kaynak chiaki-ng üzerine kuruludur
(AGPL-3.0, https://github.com/streetpea/chiaki-ng). Sony ile bağlantısı yoktur.
APK'yı dağıtırsan kaynak kodunu da aynı lisansla paylaşman gerekir.

## APK alma
1. GitHub'da yeni bir depo aç.
2. Bu klasörün içindekileri yükle. `.github/workflows/apk.yml` yolu aynen korunmalı
   (telefonda: Add file > Create new file ile bu yolu yazıp içeriği yapıştır).
3. Actions sekmesi > APK > Run workflow.
4. Bitince çalışmanın altındaki `UzakKol-apk` dosyasını indir, zip'i aç, APK'yı kur.

## Kontrolcüler
- DualSense: Android 8.0+
- DualSense Edge: Android 10+ (altında yok sayılır ve uyarı gösterilir). Arka tuşlar ayrıca eşlenmez.
- Uyarlanabilir tetik desteği eklenmedi.
- Android 12 öncesi tuş dönüşümü gerçek cihazda denenmedi.

## Eşleştirme
Konsolda Remote Play'i aç, bağlantı kodunu al ve PSN Account-ID'ni uygulamadaki kayıt ekranına gir.
