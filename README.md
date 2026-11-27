# Smart Clipboard Manager (Akıllı Pano Yöneticisi)

Python ile geliştirilmiş, arka planda Windows sistem panosunu (clipboard) dinleyen, kopyalanan içerikleri otomatik olarak **KOD**, **URL** ve **METİN** kategorilerine ayıran hafif bir komut satırı (CLI) aracıdır.

## Özellikler
- **Otomatik Takip:** Arka planda çalışarak kopyalanan yeni içerikleri anlık yakalar.
- **Akıllı Kategorizasyon:** İçeriğin yapısına göre otomatik etiketleme (`URL`, `KOD`, `METİN`) yapar.
- **Hızlı Arama ve Geri Yükleme:** Anahtar kelime veya kategoriye göre geçmişte arama yapar ve seçilen kaydı tek komutla tekrar panoya kopyalar.
- **Yerel JSON Depolama:** Son 50 kaydı yerel diskte saklar.
- **Sıfır Harici Bağımlılık:** Yalnızca Python standart kütüphanelerini (`ctypes`, `threading`, `json`) kullanır.

## Kurulum ve Çalıştırma

Windows üzerinde Python 3.8 veya üzeri yüklü bir sistemde doğrudan çalıştırabilirsiniz:

```bash
git clone https://github.com/yusufcalii/smart-clipboard-manager.git
cd smart-clipboard-manager
python clipboard_manager.py