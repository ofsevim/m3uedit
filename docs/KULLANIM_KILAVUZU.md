# Kullanım kılavuzu

[Kurulum](../QUICKSTART.md) · [Dağıtım](DEPLOYMENT.md)

## Liste yükleme

Başlangıç ekranındaki kartlardan URL girin veya dosya seçin; liste yüklendikten sonra üstteki
**Yeni liste yükle** bölümünden yeni kaynak açabilirsiniz. TR filtresini seçip **Listeyi Çek ve Tara**
(veya **Listeyi İndir ve Aç**) düğmesine basın. Boş/hatalı kaynak mevcut listeyi silmez.
URL HTTP/HTTPS olmalı; özel ağ kaynağı varsayılan olarak engellenir. Dosya sınırı 50 MB'dır.

## Kanallar

Sol menüden grup/tür/durum filtreleyin, **📋 Kanallar** sekmesinde kanal veya grup arayın.
Tabloda ad, grup, URL ve Logo URL düzenlenebilir; durum/tür otomatik hesaplanır. Dinamik satırlar eklenip silinebilir.
**Tablodaki Düzenlemeleri Listeye Kaydet** yalnızca görünür satırlardaki işlemleri uygular.
Görünmeyen kanallar, logolar ve EPG bilgileri korunur. Geçersiz URL veya boş ad kayıt işlemini durdurur.
URL değişince eski sağlık sonucu sıfırlanır. Filtre değişmeden kaydedilmemiş değişikliklerinizi önce kaydedin.

**Sağlık Kontrolü** seçilen kapsam ve limite göre HEAD/kısa GET denemesi yapar.
Aktif, yetki gerekli, VPN gerekebilir, zaman aşımı gibi sonuçlar oynatma garantisi değildir.
**Ölüleri Temizle** ve **Sadece Çalışanlar** ana listeye uygulanır; silme öncesi M3U yedeği indirin.

## Oynatıcı

**▶ Oynatıcı** sekmesinde kanal seçildiğinde HLS/MPEG-TS oynatma başlar. Yerelde oturuma özel proxy,
cihaz User-Agent'ı ve sağlayıcı Referer ayarını kullanır.
Doğrudan oynatma seçeneği sağlayıcı CORS/HTTPS kurallarına bağlıdır.
Uzak HTTPS sunucularda kendi reverse proxy'niz yoksa varsayılan bulut HTTPS rölesi (`PLAYER_CLOUD_PROXY_URL`)
kullanılır; kendi gateway'iniz veya gizlilik ayarlarınız için [HTTPS dağıtım ayarları](DEPLOYMENT.md) belgesine bakın.
DRM koruması ve tarayıcının desteklemediği codec'ler harici oynatıcı gerektirebilir.

## İndir & Paylaş

**📤 İndir & Paylaş** sekmesinde önce görünen/tüm kanallar kapsamını ve M3U/M3U8/CSV/JSON/TXT/VPN Köprüsü M3U formatını seçin.
**📦 Dosyayı Hazırla**, ardından **📥 İndir** düğmesini kullanın.
Veri/format değişirse dosyayı yeniden hazırlayın. M3U8 dosyası UTF-8 M3U listesidir.

**📡 Yerel Link Hazırla** oturuma özel bir snapshot yayımlar.
TV için LAN paylaşımı açılmalıdır; linkteki anahtar gizlidir. Düzenlemeden sonra linki yeniden hazırlayın.
**Harici Paylaşım** listeyi seçilen HTTPS paste servisine gönderir. URL içindeki kullanıcı bilgileri/token'lar da
aktarılır; onay kutusu seçilmeden gönderim yapılmaz. Harici linkler ayrı snapshot'lardır.

## Ağ / Proxy

**⚙️ Ağ / Proxy** sekmesinde HTTP/HTTPS upstream proxy adresi, cihaz profili ve sağlayıcının Referer başlığını ayarlayın.
SOCKS doğrudan desteklenmez; istemcinizin HTTP portunu kullanın. Proxy adresi girmek VPN hizmeti sağlamaz.
Ayarlar yalnızca sizin oturumunuza uygulanır.
