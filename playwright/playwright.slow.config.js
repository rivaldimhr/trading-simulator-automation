// @ts-check
// Mode lambat untuk demo: browser terlihat, jeda 1 detik di setiap aksi,
// dan jeda 3 detik di akhir setiap test agar hasilnya bisa dibaca.
// Jalankan: npm run test:slow
const base = require('./playwright.config');

module.exports = {
  ...base,
  timeout: 120_000,
  metadata: { pauseAfterTestMs: 3_000 },
  use: {
    ...base.use,
    headless: false,
    launchOptions: { slowMo: 1_000 },
  },
};
