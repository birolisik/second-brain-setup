# İkinci Beyin — Claude Code ile kendi bilgi kasan

[English](README.md) · **Türkçe**

Notların, konuşmaların, kararların ve kuralların tek bir klasörde birikir; **Claude** onları okur, düzenler, birbirine bağlar ve her oturumda seni sıfırdan tanımaya çalışmaz. Kurulum **tek bir mesajla** yapılır: Claude sana birkaç soru sorar, eksik programları kurar, kasanı hazırlar.

> Her şey senin bilgisayarında, düz Markdown dosyalarında durur. Sunucu ya da ek hesap yoktur.

**Senin dilinde çalışır.** Bu depodaki dosyalar İngilizcedir. Kurulumda dilini seçersin; Claude seninle o dilde konuşur, notlarını o dilde yazar.

**İçindekiler:** [Nasıl çalışır](#nasıl-çalışır) · [Kurulum](#kurulum) · [İlk hafta](#ilk-hafta) · [Günlük kullanım](#günlük-kullanım) · [Kaynaklarını içeri al](#kaynaklarını-içeri-al) · [Örnek wiki sayfası](#örnek-wiki-sayfası) · [Kurallar](#kurallar) · [Otomatik korumalar](#otomatik-korumalar) · [Sağlık kontrolü ve yedek](#sağlık-kontrolü-ve-yedek) · [Klasörler](#klasörler) · [Güncelleme](#güncelleme) · [Kendi ajanını ekle](#kendi-ajanını-ve-skillini-ekle) · [Gizlilik](#gizlilik) · [Sorun giderme](#sorun-giderme) · [Sık sorulanlar](#sık-sorulanlar)

## Nasıl çalışır

```
 raw/            →     wiki/            →     sen sorarsın
 ham kaynaklar         kalıcı bilgi           Claude önce wiki'den cevaplar
 (ChatGPT, Notion,     (kim olduğun, işin,
  notlar, web)          projeler, kararlar)
        ↑                    ↑
     sen koyarsın      yalnız "kütüphaneci" ajan yazar,
                       senin onayınla
```

- **Ham kaynak bir kez işlenir**, bilgi wiki sayfalarında birikir (Andrej Karpathy'nin "LLM Wiki" fikri). Aynı soruyu her seferinde baştan araştırmaz.
- **Onay kapısı:** Senin hakkında yeni bir bilgi ya da kural, sen onaylamadan kalıcı bilgiye girmez; önce `inbox/`'a öneri olarak düşer.
- **Her bilgi kaynağını taşır:** hangi konuşmadan, hangi belgeden, hangi tarihte geldiği yazılıdır.
- **Gizli bilgi koruması:** şifre, anahtar, token dosyalara yazılmaz; her kayıttan (commit) önce otomatik taranır.
- **Kaldığın yerden devam:** oturum sonunda kısa bir kart yazılır, sonraki oturum oradan başlar.
- **Az token:** Claude her oturumda yalnız kısa bir çekirdeği ve katalogu okur, gerisini ihtiyaç oldukça açar.

## Kurulum

**Gerekenler:** Windows, macOS ya da Linux · bir Claude aboneliği · Claude Code.

1. **Claude Code'u kur** — masaüstü uygulaması: [claude.ai/download](https://claude.ai/download) (Code sekmesi) ya da terminal sürümü.
2. **İkinci beynin duracağı boş bir klasör aç.** Örneğin Belgeler içinde `IkinciBeyin`. Claude Code'u bu klasörde başlat.
3. **Şu mesajı yapıştır:**

```
https://github.com/birolisik/second-brain-setup adresindeki INSTALL.md dosyasını oku ve ikinci beynimi bu klasöre kur.
```

Claude gerisini halleder:

- Sana dilini, adını, ne iş yaptığını, bu kasadan ne beklediğini ve elindeki kaynakları sorar.
- Git, Python ve (istersen) Obsidian yoksa kurar. Her komut için Claude Code senden izin ister, onay vermen yeterli.
- Şifre isteyen bir adım olursa (Mac'te Homebrew, Linux'ta `sudo`) komutu sana verir, kendin çalıştırırsın.
- Kasanı cevaplarına göre doldurur, sağlık kontrolünü çalıştırır, ilk kaydı atar.

Bitince Claude Code'u kapatıp vault klasöründe yeniden aç. Kurulum genelde 10–20 dakika sürer; çoğu, eksik programların inmesini beklemektir.

## İlk hafta

Kasa boş başlar; ilk hafta onu tanıtmakla geçer. Sırayla:

1. **Kimliğini düzelt.** `wiki/me/identity.md` kurulumdaki cevaplarından yazıldı. Oku; eksik ya da yanlış olanı Claude'a söyle ("kimliğime ekle: …"). Öneri `inbox/`'a düşer, onaylayınca yerine yazılır. Bu sayfa her oturumda okunur, kısa ve doğru olması önemli.
2. **İlk kaynağını içeri al.** En kolayı ChatGPT ya da Claude dışa aktarımın (aşağıda). Kütüphaneci senin hakkında bulduklarını öneri olarak getirir.
3. **Not almaya başla.** Aklına geleni `not: …` diye yaz. Gün sonunda `inbox'ı işle` de; notlar tek tek önüne gelir.
4. **Bir proje sayfası aç.** "X projemi wiki'ye ekle" de, anlat. Kütüphaneci `wiki/projects/` altında sayfa açar, durumunu ve tarihini yazar.
5. **Kendi kurallarını ekle.** "Kural ekle: bana hep kısa cevap ver" gibi.
6. **Hafta sonunda:** `lint yap` (tutarlılık taraması) ve `sağlık kontrolü yap`. İstersen ilk yedeği al.

## Günlük kullanım

| Ne dersin | Ne olur |
|---|---|
| `not: …` | Not `inbox/notes/`'a olduğu gibi kaydedilir |
| `inbox'ı işle` | Notlar, öneriler ve web kırpıntıları tek tek önüne gelir; onayladıkların wiki'ye girer |
| Dosyayı `raw/<tür>/` içine koyup `ingest et` | Kaynak işlenir (ingest: içeri alma), ilgili wiki sayfaları güncellenir |
| `veri çek: gemini` | Başka bir yapay zekâdaki bilgini almak için hazır soru verir |
| `lint yap` | Tutarlılık taraması: çelişki, eskimiş bilgi, kaynaksız iddia, bağlantısız sayfa |
| `sağlık kontrolü yap` | Yedek, sır taraması ve otomatik kontrollerin çalışıp çalışmadığını gösterir |
| `yedek al` | Tam yedeği alır (aşağıda) |
| `oturumu kapat` | Kaldığın yer karta yazılır, iş kaydedilir |
| `kaldığımız yerden devam` | Son karttan sürer |
| `güncelle` | Yeni sürüm varsa motor güncellenir |
| Herhangi bir soru | Önce wiki'den cevaplanır; wiki'de yoksa bunu söyler, uydurmaz |

## Kaynaklarını içeri al

**Yapay zekâ sohbet geçmişin.** Yıllardır ChatGPT ya da Claude'la konuştuysan seni en iyi anlatan kaynak budur.

| Kaynak | Nereden alınır | Nereye konur |
|---|---|---|
| ChatGPT | Ayarlar → Veri kontrolleri → Dışa aktar (e-postayla zip gelir) | `raw/chatgpt/` |
| Claude (claude.ai) | Ayarlar → Gizlilik → Verileri dışa aktar | `raw/claude/` |
| Notion | Ayarlar → Dışa aktar → Markdown & CSV | `raw/notion/` |

Menü adları uygulamalar güncellendikçe değişebilir. Zip'i aç, klasöre koy, Claude'a `ingest et` de. Büyük bir dışa aktarım parça parça işlenir; her parçadan sonra öneriler önüne gelir.

**Başka yapay zekâlar (Gemini, Perplexity …).** Tam dışa aktarımı olmayan uygulamalar için `veri çek: <uygulama>` de. Claude sana o uygulamaya yapıştıracağın hazır bir soru verir ("benim hakkımda bildiğin her şeyi kaynağıyla yaz" gibi), sen cevabı geri getirirsin. Cevaptaki tahminler ve uydurmalar onay kapısında elenir. Ayrıntı: `tools/import-ai/README.md`.

**Web sayfaları.** Tarayıcına resmî **Obsidian Web Clipper** eklentisini kurup kasanın şablonunu yüklersen, okuduğun sayfa tek tıkla `inbox/web/`'e düşer. `inbox'ı işle` dediğinde arşive taşınır, senin için önemli kısmı öneri olur. Kurulum: `tools/web-clipper/README.md`.

**Kendi dosyaların.** PDF, toplantı notu, transkript… `raw/` altında uygun bir klasöre koy, `ingest et` de.

## Örnek wiki sayfası

Birkaç hafta sonra bir proje sayfası şöyle görünür:

```markdown
---
title: Kitap çevirisi
type: project
sensitivity: normal
updated: 2026-03-04
review_on: 2026-05-03
summary: Yayınevi için çevrilen kitap; teslim tarihi, ilerleme ve kararlar.
---
# Kitap çevirisi

Yayınevi için 320 sayfalık bir romanın çevirisi. (status: active, as of 2026-03-04) (source: user, session 2026-03-04)

## İlerleme
- 12 bölümün 7'si bitti. (source: user, session 2026-03-04)
- Teslim tarihi 30 Nisan. (önceden 15 Nisan, 2026-02-20'ye kadar) (source: chatgpt 2026-02-20 a1b2c3)

## Kararlar
- Karakter adları çevrilmeyecek. (source: user, session 2026-01-28)
```

Her satır nereden geldiğini, değişen bilgi eski hâlini, zamanla değişen şey durumunu ve tarihini taşır. Metin senin dilindedir; `title` gibi alan adları ile `source:` ve `status:` sözcükleri İngilizce kalır, çünkü araçlar bunları okur.

## Kurallar

Kasa 14 kuralla gelir (`engine/RULES.md`). Kısaca:

| # | Kural | Ne demek |
|---|---|---|
| 1 | Tek yazar | Wiki'ye yalnız kütüphaneci yazar; diğer ajanlar öneri bırakır |
| 2 | Onay kapısı | Senin hakkında yeni bilgi, sen onaylamadan wiki'ye girmez |
| 3 | Kaynak zorunlu | Her bilgi kaynağını ve tarihini taşır |
| 4 | Oynak bilgi tarihli | Fiyat, bakiye, takipçi sayısı tarihiyle yazılır ya da kaynağına işaret edilir |
| 5 | Üstüne yazma | Değişen bilginin eskisi "(önceden …)" diye korunur |
| 6 | Uydurma yok | Emin olunmayan şey soru olarak `inbox/open-questions.md`'ye gider |
| 7 | Gizli bilgi yok | Şifre, anahtar, token yazılmaz; görülürse `[REDACTED]` |
| 8 | Unutulan unutulur | "Bunu unut" dediğin konu hiçbir yere alınmaz |
| 9 | Her iş bir kayıt | Her değişiklik ayrı commit; geri almak kolay |
| 10 | Durum etiketi | Proje, iş gibi şeyler durumunu taşır; bilinmiyorsa `unclear` (belirsiz), asla `active` (aktif) varsayılmaz |
| 11 | Geçmiş geçmişte kalır | Eski bir bilgi güncel kaynak olmadan "şu an böyle" diye yazılmaz |
| 12 | Oturum kartı | Oturum biterken kaldığın yer kısa bir karta yazılır |
| 13 | Bağlam uyarısı | Oturum çok uzayınca Claude seni uyarır, yeni oturum önerir (uzun oturum çok token harcar) |
| 14 | Açık itiraz | İsteğin kasadaki bilgiyle çelişirse Claude sessizce geçmez, söyler; kararı sen verirsin |

Kendi kurallarını `CLAUDE.md`'nin "Extra rules" (ek kurallar) bölümüne ya da Claude'a "kural ekle: …" diyerek eklersin.

## Otomatik korumalar

Bunlar sen bir şey demeden çalışır (Claude Code hook'ları, yani otomatik tetikleyiciler):

- **Oturum başı:** Claude açılınca dilini, son oturum kartını, kaydedilmemiş değişiklik sayısını ve okuma sırasını görür. Bağlam sıkıştırıldıktan sonra da aynı hatırlatma gelir. Güncelleme bildirimini açtıysan günde bir kez yeni sürüm var mı diye bakar.
- **Ortak dosya kilidi:** Aynı kasada iki Claude oturumu açıksa `log.md`, `index.md` gibi ortak dosyalara ve kayda (commit) sırayla yazarlar; biri bitirene kadar diğeri bekler.
- **Oturum sonu:** Claude cevabını bitirdiğinde kaydedilmemiş değişiklik varsa bir kez hatırlatır: kaydı at, gerekiyorsa oturum kartını yaz.
- **Kayıt öncesi sır taraması:** Her commit'ten önce eklenen dosyalar şifre, API anahtarı, token, özel anahtar için taranır; bulursa kaydı durdurur. Yanlış alarmı `tools/secret-allowlist.txt`'ye eklersin.
- **Lint:** `lint yap` dediğinde eksik başlık bilgisi, kaynaksız satır, kırık bağlantı, eskimiş durum etiketi ve bakılma zamanı gelmiş sayfalar listelenir; anlam gerektiren düzeltmeyi kütüphaneci önerir.

Oturum başı, oturum sonu ve kilit betikleri hata verirse sessizce çekilir, oturumunu durdurmaz. Bir şeyi durduran tek kontrol sır taramasıdır; o da yalnız kaydı durdurur.

## Sağlık kontrolü ve yedek

**`sağlık kontrolü yap`** (ya da `python tools/health.py`) beş şeye bakar ve her birine OK ya da WARN yazar: son yedeklerin tarihi, kayıt öncesi sır taramasının bağlı olup olmadığı, kasada sır kalıp kalmadığı, otomatik korumaların yerinde olup olmadığı ve kaydedilmemiş değişiklik. Hiçbir dosyayı değiştirmez.

**Yedek** isteğe bağlıdır ama önerilir:

| Yedek | Ne içerir | Nereye | Komut |
|---|---|---|---|
| Tam yedek | Her şey, bütün geçmişiyle | Bilgisayarında ayrı bir klasör (ideali ayrı disk) | `yedek al` ya da `python tools/backup.py full` |
| Bilgisayar dışı | Aynısı | USB / harici disk | `python tools/backup.py full --target E:\backup` |
| Özelsiz kopya | Özel sayfalar çıkarılmış hâli | Kendi **özel (private)** GitHub deponda | `python tools/backup.py github` (önce dener), `--push` ile gönderir |

GitHub kopyası gönderilmeden önce beş kontrolden geçer: özel klasörler yok, hassas sayfa yok, sır yok, senin yazdığın **hassas kelimeler** (ad, adres, kurum…) geçmiyor ve özel sayfalardan cümle sızmamış. Bir kontrol bile geçmezse gönderilmez. Ayrıntı ve geri yükleme: `tools/backup/README.md`.

## Klasörler

| Klasör | Ne tutar |
|---|---|
| `raw/` | Ham kaynaklar; hiç düzenlenmez |
| `wiki/` | Kalıcı bilgi; `wiki/me/identity.md` her oturumda okunan kısa çekirdek |
| `inbox/` | Öneriler, açık sorular; `inbox/notes/` senin ham notların, `inbox/web/` web kırpıntıları |
| `workspace/` | Ajanların taslakları, oturum kartları |
| `agents/`, `.claude/agents/` | Ajan tanımları ve yeni ajan şablonu |
| `.claude/skills/` | Skill'ler; `vault-capture` "not: …", "oturumu kapat" gibi kayıt komutlarını yürütür |
| `tools/` | Tutarlılık taraması, sağlık kontrolü, sır taraması, yedek, otomatik korumalar |
| `engine/` | Ortak kurallar ve sürüm bilgisi (güncellemede yenilenir) |
| `index.md` | Bütün wiki sayfalarının katalogu; Claude önce buna bakar |
| `log.md` | Kim, ne zaman, ne yaptı |
| `config.json` | Dilin, adın ve güncelleme bildirimi ayarı |
| `CLAUDE.md` | **Senin** dosyan: adın ve kendi kuralların |

## Güncelleme

Yeni sürüm çıkınca (açtıysan) oturum başında bir satır görürsün. Claude'a **`güncelle`** demen yeter:

- Yalnız **motor** dosyaları yenilenir (kurallar, araçlar, kütüphaneci, otomatik korumalar).
- Notlarına, wiki'ne, `CLAUDE.md`'ne **dokunulmaz**.
- Bir motor dosyasını kendin değiştirdiysen ezilmez; Claude farkı gösterip sorar: yenisi mi, seninki mi, birleştirelim mi.
- Önce bir kayıt noktası (commit) atılır; beğenmezsen geri dönülür.

Değişiklikler: [`CHANGELOG.md`](CHANGELOG.md).

## Kendi ajanını ve skill'ini ekle

Şablon kişisel ajan ya da skill içermez, yalnız çekirdek gelir (kütüphaneci ajanı ve `vault-capture` skill'i). Kasanı kendi işine göre büyütürsün:

- **Ajan:** `agents/_template.md`'yi kopyala ya da Claude'a "şu iş için bir ajan tanımla" de. Ajan `.claude/agents/` altına yazılır, `agents/REGISTRY.md`'ye kaydedilir. Kurallar aynen geçerlidir: wiki'ye yazmaz, öneri bırakır.
- **Skill:** `.claude/skills/<ad>/SKILL.md` olarak durur. Claude'a "şu işi skill yap" diyebilirsin.
- **`vault-capture`'i sohbette kullanmak:** Claude masaüstü sohbetinde de "not: …" demek istersen `.claude/skills/vault-capture` klasörünü zip'leyip skill olarak yükle.

**Birkaç fikir:**

- Haftalık özet: geçen haftanın log'undan ve kartlarından kısa rapor.
- Kendi tonunla yazan içerik ajanı: wiki'deki üslup kurallarına göre e-posta, gönderi, metin taslağı.
- Toplantı notu ajanı: transkripti `raw/`'a alır, kararları ve yapılacakları öneri yapar.
- Okuma listesi: kırptığın sayfalardan konu konu özet.
- Bir yönetici ajan ve altında uzman ajanlar: işi anlayıp doğru uzmana dağıtan bir yapı.

## Gizlilik

- Kasa senin bilgisayarında durur. Claude'la çalışırken okuduğu bölümler, her Claude Code oturumunda olduğu gibi işlenmek üzere Claude'a gönderilir.
- `wiki/private/` altındaki hassas sayfalar (sağlık, para, ilişkiler) dışarı giden hiçbir metne (e-posta, gönderi, CV taslağı) alıntılanmaz.
- Yedek istersen GitHub'da **özel (private)** bir depo ya da harici disk kullan. Bu şablon deposuna asla push etme; kurulum zaten kasanı buna bağlamaz.
- Güncelleme bildirimi açıksa, oturum başında günde bir kez GitHub'dan yalnız son sürüm numarası okunur. Kapatmak için `config.json`'da `update_check`'i `false` yap.

## Sorun giderme

**Windows'ta `python` yazınca Microsoft Store açılıyor.** O gerçek Python değil, Store kısayoludur. Claude'a "Python'u kur" de; kurulumdan sonra Claude Code'u kapatıp aç ki yeni yol görünsün.

**Oturum başında kart görünmüyor ya da hook hatası var.** `sağlık kontrolü yap` de. "Claude hooks" satırı WARN ise Claude'a göster; genelde Python komutunun adı (`python` / `python3`) değişmiştir, `.claude/settings.json` yeniden üretilir.

**Kurulum yarıda kesildi.** Aynı mesajı aynı klasörde tekrar yapıştır. Claude klasörün boş olmadığını görür ve sorar; kurulum tamamlanmışsa yeniden kurmayı reddeder. Emin olmak istersen klasörü silip baştan kur.

**Kayıt (commit) sır taraması yüzünden durdu.** Çıktı hangi dosyada ne bulduğunu (değeri maskeleyerek) söyler. Gerçek bir sırsa dosyadan çıkar; yanlış alarmsa çıktıdaki parmak izini `tools/secret-allowlist.txt`'ye ekle.

**"Another session holds the lock" (kilit başka oturumda) uyarısı.** Aynı kasada başka bir Claude oturumu ortak dosyaya yazıyor; genelde 30 saniye içinde açılır. Çökmüş bir oturumdan kaldıysa 10 dakikada kendiliğinden düşer ya da Claude'a "kilidi aç" de.

**Her cevaptan sonra "kaydedilmemiş değişiklik" hatırlatması.** İş bittiyse "kaydet" de; Claude log satırını yazıp commit atar.

**Her komutta izin soruyor.** Claude Code'un güvenlik davranışı budur; ne yapılacağını görüp onaylarsın. Sık kullandığın güvenli komutlara Claude Code ayarlarından kalıcı izin verebilirsin.

## Sık sorulanlar

**Obsidian şart mı?** Hayır. Her şey düz dosya; Claude Obsidian olmadan da çalışır. Obsidian notları görsel gezmek, sayfalar arası `[[bağlantıları]]` takip etmek ve web kırpıcısını kullanmak için güzeldir.

**Codex, Gemini gibi başka araçlarla çalışır mı?** Evet, bazı sınırlarla. Kasa düz dosyalardan oluşur; klasörü açabilen her yapay zekâ aracı notlarını okur ve kurallara göre çalışabilir. Kökteki `AGENTS.md` onları kurallara yönlendirir (kendiliğinden okumayan araçta ilk mesajda "AGENTS.md'yi oku" de). Kayıt öncesi sır taraması git'e bağlı olduğu için her araçta çalışır; lint, sağlık kontrolü ve yedek de birer Python komutudur. Claude Code'a özgü olanlar: oturum başı ve sonu hook'ları, ortak dosya kilidi, kütüphaneci ajanı, `vault-capture` skill'i, tek mesajla kurulum ve güncelleme. Testler yalnız Claude Code'la yapıldı. Aynı kasada iki farklı aracı aynı anda çalıştırma; kilit yalnız Claude Code oturumları arasında işler.

**Dili sonradan değiştirebilir miyim?** Evet. Claude'a söyle ya da `config.json` ile `CLAUDE.md`'deki dili değiştir. Var olan notların, sen çeviri istemedikçe olduğu gibi kalır.

**Ne kadar yer kaplar?** Boş kurulum 1 MB'tan az. Büyüyen kısım senin koyduğun ham kaynaklardır.

**Kasamı başka bilgisayara taşıyabilir miyim?** Evet. Klasörü kopyala (ya da tam yedekten geri yükle), yeni bilgisayarda Claude Code'u o klasörde aç ve "sağlık kontrolü yap" de.

**Claude yanlış bir şey yazarsa?** Senin hakkındaki yeni bilgi onayından geçer ve her değişiklik ayrı kayıttır; Claude'a "son değişikliği geri al" diyebilirsin.

## Lisans

MIT — bkz. [`LICENSE`](LICENSE).
