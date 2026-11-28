// UI automation Trading Simulator (Part 2 QA Pre-Test).
// ID test (UI-040 s.d. UI-050) dipakai juga di README dan Bug Report (BUG-001, BUG-003).
const { test, expect } = require('@playwright/test');
const { TradingPage } = require('../pages/TradingPage');

const BUY_AMOUNT = 0.0001; // BTC (~Rp 105.000)
const SELL_AMOUNT = 0.0005; // BTC, akun tester punya 0.05 BTC

test.describe('Trading Simulator - basic trading flow', () => {
  /** @type {TradingPage} */
  let trading;

  test.beforeEach(async ({ page }) => {
    trading = new TradingPage(page);
    await trading.open();
  });

  // Mode lambat (npm run test:slow): tahan browser sebentar agar hasil akhir terlihat
  test.afterEach(async ({ page }, testInfo) => {
    const pause = testInfo.config.metadata.pauseAfterTestMs;
    if (pause) await page.waitForTimeout(pause);
  });

  test('UI-040 | Halaman trading simulator termuat lengkap', async () => {
    await expect(trading.pairSymbol).toHaveText('BTC/IDR');
    await expect(trading.lastPrice).toHaveText(/^Rp [\d.]+$/);
    await expect(trading.priceChange).toBeVisible();
    await expect(trading.liveFeed).toBeVisible();
    await expect(trading.amountInput).toBeVisible();
    await expect(trading.submitButton).toHaveText(/BELI BTC/i);
  });

  test('UI-041 | Beli BTC (market) dengan jumlah valid', async () => {
    await trading.buyTab.click();
    const idrBefore = await trading.availableAmount();
    const ordersBefore = await trading.historyCount();

    await trading.buy(BUY_AMOUNT);

    await expect(trading.successToast).toContainText(`Order Market BUY ${BUY_AMOUNT} BTC berhasil dieksekusi`);
    await expect(trading.historyRows).toHaveCount(ordersBefore + 1);
    await expect(trading.historyRows.first()).toContainText(/MARKET\s*BUY/);
    await expect(trading.historyRows.first()).toContainText('Terisi');
    await expect.poll(() => trading.availableAmount()).toBeLessThan(idrBefore);
  });

  test('UI-042 | Jual BTC (market) dengan jumlah valid', async () => {
    await trading.sellTab.click();
    const btcBefore = await trading.availableAmount();
    const ordersBefore = await trading.historyCount();

    await trading.sell(SELL_AMOUNT);

    await expect(trading.successToast).toContainText(`Order Market SELL ${SELL_AMOUNT} BTC berhasil dieksekusi`);
    await expect(trading.historyRows).toHaveCount(ordersBefore + 1);
    await expect(trading.historyRows.first()).toContainText(/MARKET\s*SELL/);
    await expect.poll(() => trading.availableAmount()).toBeCloseTo(btcBefore - SELL_AMOUNT, 6);
  });

  test('UI-043 | Beli dengan jumlah kosong ditolak', async () => {
    const ordersBefore = await trading.historyCount();

    await trading.buy('');

    await expect(trading.errorToast).toContainText('Masukkan jumlah aset yang valid');
    await expect(trading.successToast).toHaveCount(0);
    await expect(trading.historyRows).toHaveCount(ordersBefore);
  });

  test('UI-046 | Beli melebihi saldo ditolak', async () => {
    const ordersBefore = await trading.historyCount();

    await trading.buy(1); // 1 BTC >> saldo Rp 50.000.000

    await expect(trading.errorToast).toContainText('Saldo IDR tidak mencukupi');
    await expect(trading.successToast).toHaveCount(0);
    await expect(trading.historyRows).toHaveCount(ordersBefore);
  });

  test('UI-049 | Double click tombol Beli hanya membuat 1 order', async () => {
    const ordersBefore = await trading.historyCount();
    await trading.buyTab.click();
    await trading.marketTab.click();
    await trading.amountInput.fill(String(BUY_AMOUNT));

    await trading.submitButton.dblclick();

    await expect(trading.successToast).toHaveCount(1);
    await trading.page.waitForTimeout(1_000);
    await expect(trading.historyRows, 'Hanya boleh ada 1 order baru').toHaveCount(ordersBefore + 1);
  });

  // Ditemukan saat eksplorasi: jumlah dengan tepat 3 desimal (0.001) dibaca sebagai 1 BTC,
  // sehingga total biaya 1000x lebih besar. Test ini GAGAL selama bug masih ada.
  test('UI-050 | Total biaya untuk jumlah 0.001 BTC dihitung benar', async () => {
    await trading.buyTab.click();
    await trading.marketTab.click();
    await trading.amountInput.fill('0.0001');
    const totalFor00001 = TradingPage.parseNumber(await trading.totalCost.innerText());

    await trading.amountInput.fill('0.001');
    const totalFor0001 = TradingPage.parseNumber(await trading.totalCost.innerText());

    // 0.001 BTC harus ~10x total 0.0001 BTC (toleransi 1% untuk pergerakan harga live)
    expect(totalFor0001 / totalFor00001).toBeGreaterThan(9.9);
    expect(totalFor0001 / totalFor00001).toBeLessThan(10.1);
  });
});
