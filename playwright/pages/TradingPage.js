// Page Object untuk Trading Simulator.
// Semua locator dikumpulkan di sini dan memakai atribut data-testid dari aplikasi.
const { expect } = require('@playwright/test');

class TradingPage {
  /** @param {import('@playwright/test').Page} page */
  constructor(page) {
    this.page = page;
    const t = (id) => page.getByTestId(id);

    // header & market
    this.portfolioValue = t('portfolio-balance-value');
    this.loginButton = t('btn-open-login');
    this.quickAccount = t('btn-quick-account-0');
    this.userProfile = t('btn-user-profile');
    this.pairSymbol = t('ticker-pair-symbol');
    this.lastPrice = t('ticker-last-price');
    this.priceChange = t('ticker-price-change');
    this.liveFeed = t('indicator-live-feed');

    // form order
    this.buyTab = t('tab-side-buy');
    this.sellTab = t('tab-side-sell');
    this.limitTab = t('tab-type-limit');
    this.marketTab = t('tab-type-market');
    this.availableBalance = t('available-balance-text');
    this.priceInput = t('input-order-price');
    this.amountInput = t('input-order-amount');
    this.totalCost = t('total-cost-text');
    this.submitButton = t('btn-submit-order');

    // toast
    this.toasts = t('toast-notification');
    this.successToast = this.toasts.filter({ has: t('toast-badge').filter({ hasText: /^SUKSES$/ }) });
    this.errorToast = this.toasts.filter({ has: t('toast-badge').filter({ hasText: /^GAGAL$/ }) });

    // tabel order
    this.ordersTable = t('orders-table');
    this.historyTab = t('tab-order-history');
    this.historyRows = this.ordersTable.locator('tbody tr');
  }

  /** Buka aplikasi, login dengan akun tester demo, tampilkan tab Riwayat Order. */
  async open() {
    await this.page.goto('/');
    await expect(this.page).toHaveTitle(/Trading Simulator/i);
    await expect(this.portfolioValue).toBeVisible();
    await this.loginButton.click();
    await this.quickAccount.click();
    await expect(this.userProfile).toBeVisible();
    await this.historyTab.click();
  }

  async marketOrder(side, amount) {
    await (side === 'buy' ? this.buyTab : this.sellTab).click();
    await this.marketTab.click();
    await this.amountInput.fill(String(amount));
    await this.submitButton.click();
  }

  buy(amount) { return this.marketOrder('buy', amount); }
  sell(amount) { return this.marketOrder('sell', amount); }

  /** Saldo tersedia di form (IDR saat tab Beli, BTC saat tab Jual). */
  async availableAmount() {
    return TradingPage.parseNumber(await this.availableBalance.innerText());
  }

  async historyCount() {
    return this.historyRows.count();
  }

  /** "Rp 49.989.447" -> 49989447, "0.0495 BTC" -> 0.0495 */
  static parseNumber(text) {
    const s = text.trim();
    if (/^Rp/i.test(s)) return Number(s.replace(/[^\d]/g, ''));
    return Number(s.replace(/[^\d.]/g, ''));
  }
}

module.exports = { TradingPage };
