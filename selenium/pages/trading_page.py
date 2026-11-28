"""Page Object Trading Simulator (Selenium).

Semua locator ada di kelas ini dan memakai atribut data-testid dari aplikasi.
"""
import os
import re
import time
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


# Mode lambat untuk demo: jeda (detik) setelah setiap klik/ketik. Contoh: SLOW_MO=1
SLOW_MO = float(os.getenv("SLOW_MO", "0"))


def tid(test_id):
    return (By.CSS_SELECTOR, f"[data-testid='{test_id}']")


class TradingPage:
    PORTFOLIO_VALUE = tid("portfolio-balance-value")
    LOGIN_BUTTON = tid("btn-open-login")
    QUICK_ACCOUNT = tid("btn-quick-account-0")
    USER_PROFILE = tid("btn-user-profile")
    PAIR_SYMBOL = tid("ticker-pair-symbol")
    LAST_PRICE = tid("ticker-last-price")
    PRICE_CHANGE = tid("ticker-price-change")
    LIVE_FEED = tid("indicator-live-feed")

    BUY_TAB = tid("tab-side-buy")
    SELL_TAB = tid("tab-side-sell")
    MARKET_TAB = tid("tab-type-market")
    AVAILABLE_BALANCE = tid("available-balance-text")
    AMOUNT_INPUT = tid("input-order-amount")
    TOTAL_COST = tid("total-cost-text")
    SUBMIT_BUTTON = tid("btn-submit-order")

    TOAST = tid("toast-notification")
    TOAST_BADGE = tid("toast-badge")
    HISTORY_TAB = tid("tab-order-history")
    HISTORY_ROWS = (By.CSS_SELECTOR, "[data-testid='orders-table'] tbody tr")

    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, 15)

    # ---------- actions ----------
    def open(self):
        """Buka aplikasi, login dengan akun tester demo, tampilkan tab Riwayat Order."""
        self.driver.get(self.base_url)
        assert "Trading Simulator" in self.driver.title
        self.wait.until(EC.visibility_of_element_located(self.PORTFOLIO_VALUE))
        self.click(self.LOGIN_BUTTON)
        self.click(self.QUICK_ACCOUNT)
        self.wait.until(EC.visibility_of_element_located(self.USER_PROFILE))
        self.click(self.HISTORY_TAB)
        return self

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()
        time.sleep(SLOW_MO)

    def fill_amount(self, amount):
        field = self.wait.until(EC.visibility_of_element_located(self.AMOUNT_INPUT))
        field.send_keys(Keys.CONTROL, "a")
        field.send_keys(Keys.BACKSPACE)
        if amount != "":
            field.send_keys(str(amount))
        time.sleep(SLOW_MO)

    def prepare_market_order(self, side, amount):
        self.click(self.BUY_TAB if side == "buy" else self.SELL_TAB)
        self.click(self.MARKET_TAB)
        self.fill_amount(amount)

    def buy(self, amount):
        self.prepare_market_order("buy", amount)
        self.click(self.SUBMIT_BUTTON)

    def sell(self, amount):
        self.prepare_market_order("sell", amount)
        self.click(self.SUBMIT_BUTTON)

    def double_click_buy(self, amount):
        self.prepare_market_order("buy", amount)
        btn = self.wait.until(EC.element_to_be_clickable(self.SUBMIT_BUTTON))
        ActionChains(self.driver).double_click(btn).perform()
        time.sleep(SLOW_MO)

    # ---------- reads ----------
    def text(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator)).text

    def is_visible(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator)).is_displayed()

    def available_amount(self):
        return self.parse_number(self.text(self.AVAILABLE_BALANCE))

    def total_cost(self):
        return self.parse_number(self.text(self.TOTAL_COST))

    def history_count(self):
        return len(self.driver.find_elements(*self.HISTORY_ROWS))

    def history_row_text(self, index=0):
        return self.driver.find_elements(*self.HISTORY_ROWS)[index].text

    def toasts(self, badge):
        """Teks semua toast dengan badge tertentu (SUKSES / GAGAL / INFO)."""
        return [t.text for t in self.driver.find_elements(*self.TOAST)
                if t.find_element(*self.TOAST_BADGE).text.strip() == badge]

    def wait_for_toast(self, badge, contains, timeout=10):
        try:
            WebDriverWait(self.driver, timeout).until(
                lambda d: any(contains in t for t in self.toasts(badge)))
            return True
        except Exception:
            return False

    @staticmethod
    def parse_number(text):
        """'Rp 49.989.447' -> 49989447, '0.0495 BTC' -> 0.0495"""
        text = text.strip()
        if text.lower().startswith("rp"):
            return int(re.sub(r"[^\d]", "", text))
        return float(re.sub(r"[^\d.]", "", text))
