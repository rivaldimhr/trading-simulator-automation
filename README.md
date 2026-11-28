# Trading Simulator – UI Automation (Playwright & Selenium)

UI automation script untuk **Part 2 – Automation Testing** pada QA Technical Test (Associate QA).

- **Aplikasi yang diuji:** https://trading-simulator-qa-test.netlify.app
- **Framework:** Playwright (JavaScript) dan Selenium (Python + pytest)
- **Pola:** Page Object Model – semua locator ada di satu file per framework
- **Bug terkait:** BUG-001 (asumsi Part 4) dan BUG-003 (ditemukan oleh UI-050) di Google Sheet tab *Bug Report*

## Cakupan test

Setiap test membuka aplikasi lalu login otomatis dengan akun tester demo (**Account-Testing-01**, saldo awal Rp 50.000.000 + 0.05 BTC).

| Test Case ID | Skenario | Expected result | Playwright | Selenium |
|---|---|---|:-:|:-:|
| UI-040 | Halaman trading simulator termuat lengkap | Pair BTC/IDR, harga, Live Feed, form order tampil | ✅ | ✅ |
| UI-041 | Market BUY 0.0001 BTC | Toast "SUKSES", baris baru di Riwayat Order, saldo IDR berkurang | ✅ | ✅ |
| UI-042 | Market SELL 0.0005 BTC | Toast "SUKSES", baris baru di Riwayat Order, saldo BTC berkurang 0.0005 | ✅ | ✅ |
| UI-043 | Beli dengan jumlah kosong | Toast "GAGAL – Masukkan jumlah aset yang valid", tidak ada order | ✅ | ✅ |
| UI-046 | Beli 1 BTC (melebihi saldo) | Toast "GAGAL – Saldo IDR tidak mencukupi", tidak ada order | ✅ | ✅ |
| UI-049 | Double click tombol Beli | Hanya 1 order tercipta | ✅ | ✅ |
| UI-050 | Total biaya untuk jumlah 0.001 BTC | Total = ~10x total 0.0001 BTC | ❌ (bug) | ❌ (bug) |

## Hasil eksekusi terakhir

`6 passed, 1 failed` di kedua framework.

> **UI-049 lulus:** double click tombol Beli hanya menghasilkan 1 order, sehingga skenario double-submit pada Part 4 (BUG-001) tidak terjadi pada versi simulator saat diuji (28 November 2026).

> **UI-050 gagal karena bug di aplikasi:** jumlah dengan tepat 3 angka desimal (mis. `0.001`, `0.002`) dibaca sebagai ribuan (`0.001` → 1 BTC), sehingga total biaya 1000x lebih besar (0.001 BTC → Rp 1.055.254.200, seharusnya ~Rp 1.055.254). Berlaku untuk Beli/Jual dan Limit/Market. Test ini sengaja dibiarkan gagal sebagai bukti di Bug Report.

## Struktur folder

```
trading-simulator-automation/
├── playwright/
│   ├── pages/TradingPage.js       # Page Object + locator
│   ├── tests/trading.spec.js      # Test case
│   ├── playwright.config.js
│   └── package.json
└── selenium/
    ├── pages/trading_page.py      # Page Object + locator
    ├── tests/test_trading.py      # Test case
    ├── conftest.py                # Setup WebDriver + screenshot saat gagal
    ├── pytest.ini
    └── requirements.txt
```

## Menjalankan Playwright

Prasyarat: Node.js 18+

```bash
cd playwright
npm install
npx playwright install chromium
npm test               # headless
npm run test:headed    # dengan browser terlihat
npm run test:slow      # mode demo: browser terlihat + jeda 1 detik tiap aksi
npm run report         # buka HTML report
```

## Menjalankan Selenium

Prasyarat: Python 3.9+ dan Google Chrome (driver diunduh otomatis oleh Selenium Manager)

```bash
cd selenium
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pytest                  # headless, report di reports/report.html
HEADLESS=0 pytest       # dengan browser terlihat (Windows PowerShell: $env:HEADLESS=0; pytest)
HEADLESS=0 SLOW_MO=1 pytest   # mode demo: jeda 1 detik tiap aksi (PowerShell: $env:HEADLESS=0; $env:SLOW_MO=1; pytest)
```

## Catatan & asumsi

- Locator memakai atribut `data-testid` yang disediakan aplikasi sehingga tahan terhadap perubahan teks/CSS. Semua locator ada di `pages/TradingPage.js` dan `pages/trading_page.py`.
- Harga BTC bergerak live, jadi assertion tidak bergantung pada angka tetap (memakai perbandingan sebelum/sesudah dan rasio).
- State aplikasi disimpan di browser; setiap test memakai browser context baru sehingga saldo selalu kembali ke nilai awal.
