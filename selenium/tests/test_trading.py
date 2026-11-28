"""UI automation Trading Simulator (Part 2 QA Pre-Test) - Selenium + pytest.
ID test (UI-040 s.d. UI-050) dipakai juga di README dan Bug Report (BUG-001, BUG-003).
"""
import time
import pytest
from selenium.webdriver.support.ui import WebDriverWait

from conftest import BASE_URL
from pages.trading_page import TradingPage

BUY_AMOUNT = "0.0001"   # BTC (~Rp 105.000)
SELL_AMOUNT = "0.0005"  # BTC, akun tester punya 0.05 BTC


@pytest.fixture
def trading(driver):
    return TradingPage(driver, BASE_URL).open()


def test_ui_040_halaman_termuat_lengkap(trading):
    assert trading.text(TradingPage.PAIR_SYMBOL) == "BTC/IDR"
    assert trading.text(TradingPage.LAST_PRICE).startswith("Rp ")
    for locator in [TradingPage.PRICE_CHANGE, TradingPage.LIVE_FEED, TradingPage.AMOUNT_INPUT]:
        assert trading.is_visible(locator)
    assert "BELI BTC" in trading.text(TradingPage.SUBMIT_BUTTON).upper()


def test_ui_041_beli_btc_market_jumlah_valid(trading):
    trading.click(TradingPage.BUY_TAB)
    idr_before = trading.available_amount()
    orders_before = trading.history_count()

    trading.buy(BUY_AMOUNT)

    assert trading.wait_for_toast("SUKSES", f"Order Market BUY {BUY_AMOUNT} BTC berhasil dieksekusi"), \
        "Pesan sukses pembelian tidak muncul"
    WebDriverWait(trading.driver, 10).until(lambda d: trading.history_count() == orders_before + 1,
                                            "Riwayat order tidak bertambah")
    row = trading.history_row_text(0)
    assert "MARKET" in row and "BUY" in row and "Terisi" in row
    assert trading.available_amount() < idr_before, "Saldo IDR tidak berkurang"


def test_ui_042_jual_btc_market_jumlah_valid(trading):
    trading.click(TradingPage.SELL_TAB)
    btc_before = trading.available_amount()
    orders_before = trading.history_count()

    trading.sell(SELL_AMOUNT)

    assert trading.wait_for_toast("SUKSES", f"Order Market SELL {SELL_AMOUNT} BTC berhasil dieksekusi"), \
        "Pesan sukses penjualan tidak muncul"
    WebDriverWait(trading.driver, 10).until(lambda d: trading.history_count() == orders_before + 1,
                                            "Riwayat order tidak bertambah")
    assert "SELL" in trading.history_row_text(0)
    assert trading.available_amount() == pytest.approx(btc_before - float(SELL_AMOUNT), abs=1e-6)


def test_ui_043_beli_jumlah_kosong_ditolak(trading):
    orders_before = trading.history_count()
    trading.buy("")
    assert trading.wait_for_toast("GAGAL", "Masukkan jumlah aset yang valid")
    assert trading.toasts("SUKSES") == []
    assert trading.history_count() == orders_before


def test_ui_046_beli_melebihi_saldo_ditolak(trading):
    orders_before = trading.history_count()
    trading.buy("1")  # 1 BTC >> saldo Rp 50.000.000
    assert trading.wait_for_toast("GAGAL", "Saldo IDR tidak mencukupi")
    assert trading.toasts("SUKSES") == []
    assert trading.history_count() == orders_before


def test_ui_049_double_click_beli_satu_order(trading):
    orders_before = trading.history_count()
    trading.double_click_buy(BUY_AMOUNT)
    assert trading.wait_for_toast("SUKSES", "berhasil dieksekusi")
    time.sleep(1)
    assert len(trading.toasts("SUKSES")) == 1
    assert trading.history_count() == orders_before + 1, "Double submit: lebih dari 1 order tercipta"


def test_ui_050_total_biaya_0_001_btc_benar(trading):
    """Bug: jumlah dengan tepat 3 desimal (0.001) dibaca sebagai 1 BTC -> total 1000x lebih besar.
    Test ini GAGAL selama bug masih ada."""
    trading.prepare_market_order("buy", "0.0001")
    total_small = trading.total_cost()
    trading.fill_amount("0.001")
    total_big = trading.total_cost()
    assert 9.9 < total_big / total_small < 10.1, \
        f"Total 0.001 BTC (Rp {total_big:,}) seharusnya ~10x total 0.0001 BTC (Rp {total_small:,})"
