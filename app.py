import asyncio
import json
import os
import sys
from dataclasses import dataclass
from datetime import datetime
import subprocess
from pathlib import Path
from playwright.async_api import async_playwright, Browser, BrowserContext, Page, Playwright
from tqdm import tqdm
from playwright_extension_runner import attach_extension, detach_extension, load_config, resolve_profile_dir, session_name
from extension_actions import execute_action_cli

logfile = "web_scrape_log.txt"


def log_exception(e, func_name):
    exc_type, exc_obj, tb = sys.exc_info()
    lineno = tb.tb_lineno
    error_message = f"\nIn {func_name} LINE.NO-{lineno} : {exc_obj}"
    print("error_message : ", error_message)
    with open(logfile, 'a', encoding='utf-8') as fp:
        fp.writelines(error_message)


def processLogger(process):
    with open(logfile, 'a', encoding='utf-8') as fp:
        fp.writelines(f'\n{datetime.now()} {process}')



@dataclass
class BrowserSession:
    playwright: Playwright
    browser: Browser
    context: BrowserContext
    page: Page

    async def close(self):
        await self.browser.close()
        await self.playwright.stop()


async def chrome_launcher() -> BrowserSession:
    while True:
        try:
            import os
            # os.environ["PLAYWRIGHT_MCP_EXTENSION_TOKEN"] = "RaPziWzdcY1pqIzcZbUWbKua5ulA1g4escMsL096IcQ"
            # res = await subprocess.Popen(['npx','-y', '@playwright/mcp@latest', '--extension'])
            print("start")
            DEBUG_PROFILE = r"C:\Users\USERNAME\AppData\Local\Google\Chrome\User Data\DevToolsActivePort"
            with open(DEBUG_PROFILE, "r", encoding="utf-8") as f:
                lines = f.read().splitlines()
            PORT = lines[0].strip()
            DEVPATH = lines[1].strip()
            result = subprocess.run(
                ["tasklist", "/FI", "IMAGENAME eq chrome.exe"],
                capture_output=True,
                text=True
            )

            if not "chrome.exe" in result.stdout:
                print("chromr is not running")
                result = subprocess.Popen(["C:\Program Files\Google\Chrome\Application\chrome.exe",
                                           r"--user-data-dir=C:\Users\USERNAME\AppData\Local\Google\Chrome\User Data", ],
                                          stdout=subprocess.DEVNULL,
                                          stderr=subprocess.DEVNULL, )
                print(result)
            print("chromr is now running")
            ws_endpoint = f"ws://127.0.0.1:{PORT}{DEVPATH}"
            print(ws_endpoint)
            pw = await async_playwright().start()
            browser = await pw.chromium.connect_over_cdp(ws_endpoint, timeout=30000)
            context = browser.contexts[0]
            page = await context.new_page()
            return BrowserSession(playwright=pw, browser=browser, context=context, page=page)
        except Exception as e:
            log_exception(e,"chrome_launcher")
            return BrowserSession(playwright=None, browser=None, context=None, page=None)


async def main():
    config = load_config(Path("chrome_profile_config.json"))
    profile_dir = resolve_profile_dir(config)
    url = os.environ.get("TEST_CDP_URL", "http:example.com/")
    channel = config.get("chrome_channel", "chrome")

    def logger(message: str):
        processLogger(message)
        print(message)

    if not profile_dir.exists():
        raise FileNotFoundError(f"Chrome profile path not found: {profile_dir}")

    path = r"C:\Users\USERNAME\PROJECT_NAME\output"
    all_data_list = []

    session = session_name(channel)
    attach_extension(session, channel, logger)
    try:
        execute_action_cli(session)
    finally:
        detach_extension(session, logger)
