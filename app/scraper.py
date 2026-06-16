import asyncio
import logging
from playwright.async_api import async_playwright
from app.config import settings

logger = logging.getLogger(__name__)

class TempMailScraper:
    def __init__(self):
        self.lock = asyncio.Lock()
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    async def start(self):
        async with self.lock:
            if not self.page:
                try:
                    self.playwright = await async_playwright().start()
                    self.browser = await self.playwright.chromium.launch(
                        headless=settings.HEADLESS,
                        args=["--no-sandbox", "--disable-setuid-sandbox"]
                    )
                    self.context = await self.browser.new_context()
                    self.page = await self.context.new_page()
                    await self.page.goto("https://tempail.com/ua/")
                    await self.page.wait_for_selector("#eposta_adres")
                except Exception as e:
                    logger.error(f"Error starting scraper: {e}")
                    await self.stop_unlocked()
                    raise

    async def stop(self):
        async with self.lock:
            await self.stop_unlocked()

    async def stop_unlocked(self):
        try:
            if self.browser:
                await self.browser.close()
        except Exception:
            pass
        try:
            if self.playwright:
                await self.playwright.stop()
        except Exception:
            pass
        self.page = None
        self.context = None
        self.browser = None
        self.playwright = None

    async def get_email(self):
        async with self.lock:
            await self._ensure_started_unlocked()
            await self.page.wait_for_selector("#eposta_adres")
            email = await self.page.locator("#eposta_adres").input_value()
            return email

    async def get_inbox(self):
        async with self.lock:
            await self._ensure_started_unlocked()
            await self._trigger_refresh_inbox_unlocked()
            return await self._get_inbox_items_unlocked()

    async def get_email_by_id(self, email_id):
        async with self.lock:
            await self._ensure_started_unlocked()
            inbox = await self._get_inbox_items_unlocked()
            target_meta = next((mail for mail in inbox if mail["id"] == email_id), None)
            if not target_meta:
                return None

            target_url = f"https://tempail.com/ua/oku/{email_id}/"
            await self.page.goto(target_url)

            try:
                await self.page.wait_for_selector("iframe[src*='oku']", timeout=5000)
                iframe_element = self.page.locator("iframe[src*='oku']")
                
                frames = self.page.frames
                frame = next((f for f in frames if "oku" in f.url), None)
                if not frame and len(frames) > 1:
                    frame = frames[1]

                body_content = ""
                if frame:
                    await frame.wait_for_selector("body")
                    body_locator = frame.locator("body")
                    body_content = (await body_locator.inner_text()).strip()
                else:
                    body_locator = iframe_element.content_frame.locator("body")
                    body_content = (await body_locator.inner_text()).strip()
            finally:
                await self.page.goto("https://tempail.com/ua/")
                await self.page.wait_for_selector("#eposta_adres")

            return {
                "id": email_id,
                "sender": target_meta["sender"],
                "subject": target_meta["subject"],
                "time": target_meta["time"],
                "body": body_content
            }

    async def refresh_email(self):
        async with self.lock:
            await self._ensure_started_unlocked()
            await self.page.wait_for_selector(".yoket-link")
            await self.page.locator(".yoket-link").click()
            await asyncio.sleep(2)
            await self.page.wait_for_selector("#eposta_adres")
            email = await self.page.locator("#eposta_adres").input_value()
            return email

    async def _ensure_started_unlocked(self):
        if not self.page:
            try:
                self.playwright = await async_playwright().start()
                self.browser = await self.playwright.chromium.launch(
                    headless=settings.HEADLESS,
                    args=["--no-sandbox", "--disable-setuid-sandbox"]
                )
                self.context = await self.browser.new_context()
                self.page = await self.context.new_page()
                await self.page.goto("https://tempail.com/ua/")
                await self.page.wait_for_selector("#eposta_adres")
            except Exception as e:
                logger.error(f"Error restoring page session: {e}")
                await self.stop_unlocked()
                raise

    async def _trigger_refresh_inbox_unlocked(self):
        try:
            await self.page.wait_for_selector(".yenile-link", timeout=2000)
            await self.page.locator(".yenile-link").click()
            await asyncio.sleep(1)
        except Exception:
            pass

    async def _get_inbox_items_unlocked(self):
        mailler_list = self.page.locator("ul.mailler li")
        count = await mailler_list.count()
        emails = []
        for i in range(count):
            item = mailler_list.nth(i)
            link_locator = item.locator("a")
            if await link_locator.count() > 0:
                href = await link_locator.get_attribute("href")
                if href and "oku" in href:
                    email_id = href.rstrip('/').split('/')[-1]
                    sender = (await item.locator(".gonderen").inner_text()).strip()
                    subject = (await item.locator(".baslik").inner_text()).strip()
                    zaman = (await item.locator(".zaman").inner_text()).strip()
                    emails.append({
                        "id": email_id,
                        "sender": sender,
                        "subject": subject,
                        "time": zaman
                    })
        return emails
