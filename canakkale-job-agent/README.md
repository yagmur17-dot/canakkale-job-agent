# canakkale-job-agent

Çanakkale (Merkez, Eceabat ve istenirse diğer ilçeler) ile uzaktan çalışma iş ilanlarını
düzenli aralıklarla toplayan, daha önce gösterdiklerini tekrar göstermeyen ve Türkçe
özetini **Telegram**'dan gönderen bir yapay zeka ajanı. Telegram'daki
**Beğendim / Geç / Başvurdum** düğmeleriyle verdiğiniz geri bildirimlerden öğrenir ve
ilanları zamanla size daha uygun sırayla gösterir.

> **Durum:** İskelet aşaması (v0.1). Ayarlar, veri modelleri, nazik HTTP istemcisi ve
> CLI hazır; kaynaklar, puanlama ve bildirim sonraki adımlarda eklenecek
> (bkz. [Yol haritası](#yol-haritası)).

---

## Nasıl çalışır?

```
 ┌────────────┐   RawJob   ┌──────────────────────────────┐   Job (yeni)  ┌────────────┐
 │ collectors │──────────▶│ pipeline                      │─────────────▶│ brain      │
 │ (kaynaklar)│            │ normalize → tekilleştir → filtre│               │ LLM puanı  │
 └────────────┘            └──────────────────────────────┘               │ + özet     │
       ▲                               │  ▲                                └─────┬──────┘
       │ robots.txt, 3–10 sn bekleme    ▼  │ görülen ilanlar                     │
       │                       ┌──────────────────┐                             ▼
       │                       │ memory (SQLite)   │◀──── geri bildirim ──┌────────────┐
       └── scheduler / cron    │ ilan, puan, run,  │                      │ notify     │
                               │ tercihler         │                      │ Telegram / │
                               └──────────────────┘                      │ e-posta    │
                                                                          └────────────┘
```

1. **Toplama** – Her kaynak `agent/collectors/` altında ayrı bir modüldür. Bir kaynak
   çökerse hata loglanır, diğerleri çalışmaya devam eder.
2. **İşleme** – İlanlar ortak biçime getirilir, URL ve "parmak izi" (başlık + şirket +
   konum) ile daha önce görülenler ayıklanır, konum ve istenmeyen kelime filtresi uygulanır.
3. **Puanlama** – LLM *yalnızca yeni ve filtreyi geçen* ilanlar için çağrılır. Yanıt JSON
   şemasıyla doğrulanır; geçersizse bir kez yeniden denenir, yine olmazsa kural tabanlı
   puana düşülür.
4. **Bildirim** – Yeni ilanlar puana göre sıralanıp Telegram'a gönderilir; Telegram'a
   ulaşılamazsa e-posta yedek kanaldır.
5. **Öğrenme** – Düğmelerle verdiğiniz geri bildirimler sonraki sıralamaları etkiler.

Varsayılan profilde (`tum_ilanlar: true`) seçili konumlardaki **tüm yeni ilanlar**
gönderilir; öğrenme yalnızca sıralamayı değiştirir, ilan gizlemez.

## Kurulum

Python 3.11 veya üstü gerekir.

```bash
git clone <depo-adresi> canakkale-job-agent
cd canakkale-job-agent
```

**uv ile (önerilen, hızlı):**

```bash
uv venv && uv pip install -e ".[dev,anthropic]"
```

**pip ile:**

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev,anthropic]"
```

`anthropic` yerine kullanacağınız LLM sağlayıcısını yazın: `openai`, `gemini`.
Ollama (yerel model) için ek paket gerekmez. JS ile yüklenen siteler için `browser`
ekleyip `playwright install chromium` çalıştırın.

Ardından ayar dosyalarını kopyalayın ve düzenleyin:

```bash
cp .env.example .env
cp profile.example.yaml profile.yaml
```

## Telegram botu oluşturma

1. Telegram'da **@BotFather** ile konuşun, `/newbot` yazın, bota bir ad verin.
2. Verilen jetonu `.env` içindeki `TELEGRAM_BOT_TOKEN` alanına yapıştırın.
3. Yeni botunuza Telegram'dan herhangi bir mesaj yazın (ör. "merhaba").
4. Tarayıcıda şu adresi açın (JETON yerine kendi jetonunuz):
   `https://api.telegram.org/botJETON/getUpdates`
5. Çıktıdaki `"chat":{"id": 123456789 ...}` sayısını `TELEGRAM_CHAT_ID` alanına yazın.
6. Deneyin: `python -m agent test-notify` *(bildirim adımında etkinleşecek)*.

## Ayarlar (`.env`)

Tüm ayarlar `.env.example` içinde açıklamalarıyla birlikte listelenmiştir. En önemlileri:

| Ayar | Açıklama |
|---|---|
| `LOCATIONS` | Virgülle ayrılmış konumlar: `canakkale_merkez`, `eceabat`, `biga`, `gelibolu`, … , `uzaktan` |
| `LLM_PROVIDER` | `anthropic`, `openai`, `gemini`, `ollama` veya `none` (yalnızca kural tabanlı) |
| `LLM_MODEL` | Boşsa sağlayıcının varsayılanı kullanılır (OpenAI/Gemini için zorunlu) |
| `LLM_MAX_JOBS_PER_RUN` | Bir çalışmada LLM'e gönderilecek en fazla ilan (maliyet tavanı) |
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | Telegram bildirimi |
| `SMTP_*` | Yedek kanal: e-posta |
| `REQUEST_DELAY_MIN/MAX` | İstekler arası rastgele bekleme (saniye, varsayılan 3–10) |
| `SCHEDULE_CRON` | `serve` için zamanlama (Europe/Istanbul), varsayılan `30 8,18 * * *` |

Gizli anahtarlar yalnızca `.env` dosyasında durur; bu dosya git'e eklenmez.

## Komutlar

```bash
python -m agent --help
python -m agent run                 # Bir kez çalış (cron / GitHub Actions için)
python -m agent run --deneme        # Bildirim göndermeden, veritabanına yazmadan dene
python -m agent serve               # Zamanlayıcıyla sürekli çalış + Telegram düğmelerini dinle
python -m agent backfill --gun 7    # Geçmiş ilanları bildirimsiz veritabanına doldur
python -m agent stats               # İstatistikler
python -m agent test-notify         # Deneme mesajı gönder
```

### cron ile

```cron
CRON_TZ=Europe/Istanbul
30 8,18 * * * cd /yol/canakkale-job-agent && .venv/bin/python -m agent run >> data/cron.log 2>&1
```

### GitHub Actions ile (örnek)

> Not: Actions her çalışmada temiz bir makine kullanır; "daha önce gösterilenler"
> bilgisinin kaybolmaması için `data/agent.db` dosyası cache/artifact ile saklanmalıdır.
> Telegram düğmeleri için `serve` (Docker) kullanımı daha uygundur.

```yaml
on:
  schedule: [{ cron: "30 5,15 * * *" }]   # UTC → 08:30 ve 18:30 İstanbul
jobs:
  run:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - uses: actions/cache@v4
        with: { path: data, key: agent-db-${{ github.run_id }}, restore-keys: agent-db- }
      - run: pip install ".[anthropic]" && alembic upgrade head && python -m agent run
        env:
          LLM_PROVIDER: anthropic
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
          TELEGRAM_BOT_TOKEN: ${{ secrets.TELEGRAM_BOT_TOKEN }}
          TELEGRAM_CHAT_ID: ${{ secrets.TELEGRAM_CHAT_ID }}
```

## Docker

```bash
cp .env.example .env    # düzenleyin
mkdir -p data
docker compose up -d --build
docker compose logs -f
```

- Veritabanı `./data/agent.db` dosyasında kalır (konteyner silinse de kaybolmaz).
- Farklı LLM sağlayıcısı için `docker-compose.yml` içindeki `EXTRAS` değerini değiştirin.
- Playwright gerekiyorsa `INSTALL_BROWSER: "true"` ve `EXTRAS: "anthropic,browser"` yapın.

## Yedekleme

Tüm hafıza tek bir dosyadadır. Ajan çalışırken güvenli yedek almak için:

```bash
sqlite3 data/agent.db ".backup data/yedek-$(date +%F).db"
```

## Etik kazıma kuralları

- Her sitenin `robots.txt` dosyasına uyulur; okunamıyorsa site atlanır.
- Aynı siteye yapılan istekler arasında rastgele 3–10 saniye beklenir.
- Gerçekçi bir User-Agent ve Türkçe dil başlığı gönderilir.
- **Giriş (üyelik) gerektiren sayfalar kazınmaz.** `requires_login = True` olan bir
  kollektör tanımlanamaz.
- Kullanım şartları otomatik erişimi yasaklayan siteler kaynak olarak eklenmez; mümkün
  olduğunda resmî API veya RSS tercih edilir.

## Geliştirme

```bash
ruff check .            # kod stili
ruff format .           # biçimlendirme
mypy                    # tip kontrolü (strict)
pytest                  # testler
```

Proje yapısı:

```
agent/
  config.py        ayarlar (pydantic-settings)
  models.py        RawJob, Job, JobScore, Feedback, Run …
  enums.py         konum, çalışma şekli, geri bildirim türleri
  collectors/      kaynaklar + nazik HTTP istemcisi
  pipeline/        normalize, tekilleştirme, filtre
  brain/           LLMClient arayüzü, adaptörler, puanlama
  memory/          SQLite, depolar, profil, öğrenilen tercihler
  notify/          Telegram, e-posta, mesaj biçimleri
  scheduler.py     APScheduler
  main.py          CLI
migrations/        Alembic
prompts/           LLM sistem promptları (.md)
tests/             pytest + kayıtlı HTML örnekleri (fixtures/)
```

Yeni kaynak eklemek için `agent/collectors/base.py` içindeki açıklamaya bakın.

## Yol haritası

- [x] 1. İskelet: ayarlar, modeller, CLI, Docker, nazik HTTP istemcisi
- [ ] 2. Veritabanı tabloları + ilk migration, depolar
- [ ] 3. İlk kaynaklar (kullanım şartları tek tek kontrol edilerek)
- [ ] 4. Normalize, tekilleştirme, filtre
- [ ] 5. Kural tabanlı puan
- [ ] 6. LLM adaptörleri ve şema doğrulamalı puanlama
- [ ] 7. Telegram bildirimi ve geri bildirim düğmeleri, e-posta yedeği
- [ ] 8. Geri bildirimden tercih öğrenme
- [ ] 9. Zamanlayıcı (`serve`) ve istatistikler
