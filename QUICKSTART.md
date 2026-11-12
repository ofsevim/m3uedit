# Hızlı başlangıç

1. Python 3.11 veya üstünü kurun.
2. `git clone https://github.com/ofsevim/m3uedit.git` ve `cd m3uedit` çalıştırın.
3. Windows: `run.bat`; Linux/macOS: `bash run.sh`.
4. Tarayıcıda http://127.0.0.1:8501 açın.

İlk çalıştırma sanal ortamı ve bağımlılıkları hazırlar. Var olan `.venv` veya `venv` kullanılır.
Başlatıcı herhangi bir çalışma dizininden çağrılabilir. `run.bat --check` / `bash run.sh --check`
kurulumu denetler; eksik ortamı bu modda oluşturmaz.

URL yapıştırın ve **Listeyi İndir ve Aç** düğmesine basın veya dosya yükleyin (liste açıkken üstteki **Yeni liste yükle** bölümünü kullanın).
Türkçe filtresi uygun kanal bulamıyorsa **🇹🇷 Sadece TR Kanalları** onay kutusunu kapatın. Hatalı yüklemelerde eski liste korunur.

**📋 Kanallar:** filtreleyin, düzenleyin, satır ekleyin/silin ve kaydedin.
Görünmeyen kanallar, logolar ve M3U metadata'sı korunur.
**▶ Oynatıcı:** kanal seçin; akış yerelde oturuma özel proxy'den, uzak HTTPS dağıtımlarda yapılandırılan röleden geçer.
**📤 İndir & Paylaş:** görünen/tüm listeyi ve formatı seçip **📦 Dosyayı Hazırla** düğmesine basın.
**⚙️ Ağ / Proxy:** HTTP proxy, cihaz profili ve sağlayıcı Referer'ını ayarlayın.

TV kullanımı: `.env.example` dosyasını `.env` olarak kopyalayıp `ENABLE_LAN_SHARING=true` yapın ve uygulamayı yeniden başlatın.
**📤 İndir & Paylaş** sekmesinde **📡 Yerel Link Hazırla** ile yerel link oluşturun. Linkteki erişim anahtarını gizli tutun.
Özel ağdaki IPTV sunucusu için ayrıca `ALLOW_PRIVATE_NETWORKS=true` gerekir.
Yerel proxy portu varsayılan 8502'dir; uygulama ve liste linki bilgisayar açıkken kullanılabilir.

Uzak sunucu ve HTTPS kurulumları için [dağıtım rehberi](docs/DEPLOYMENT.md).
