# Playwrihgt-Basic

Basic Playwright CDP (Chrome DevTools Protocol) test runner. Connects Playwright to a real Chrome instance over CDP, attaches the Playwright browser extension, runs an action CLI, and detaches cleanly.

## Files

| File | Purpose |
|------|---------|
| `app.py` | Main async CDP-driven Playwright test entry point |
| `LICENSE` | MIT License |
| `README.md` | This file |

## What app.py does

1. Reads the Chrome DevTools port from `DevToolsActivePort`.
2. Launches Chrome with the default user profile if it is not already running.
3. Connects Playwright over CDP via `chromium.connect_over_cdp(ws_endpoint)`.
4. Reuses the existing browser context (`contexts[0]`) and opens a new page.
5. Loads config from `chrome_profile_config.json` and resolves the Chrome profile directory.
6. Attaches the Playwright browser extension for the configured channel.
7. Runs `execute_action_cli(session)`.
8. Detaches the extension in a `finally` block.

Errors are logged to `web_scrape_log.txt` with file name and line number.

## Requirements

- Python 3
- [Playwright](https://playwright.dev/python/) — `pip install playwright`
- [tqdm](https://tqdm.github.io/) — `pip install tqdm`
- Google Chrome at `C:\Program Files\Google\Chrome\Application\chrome.exe`
- `playwright-cli` on PATH (used by the extension runner)

Install:

```bash
pip install playwright tqdm
playwright install chromium
```

## Configuration

Create a `chrome_profile_config.json` for your machine. This file contains local paths and a token — do not commit real values:

```json
{
  "chrome_profile_dir": "C:\\Users\\USERNAME\\AppData\\Local\\Google\\Chrome\\AutomationProfile",
  "chrome_channel": "chrome",
  "target_url": "https://example.com",
  "extension_path": "C:\\Users\\USERNAME\\PycharmProjects\\OCR_process\\my-extension",
  "headless": false,
  "log_dir": "logs",
  "PLAYWRIGHT_TOKEN": "your-token-here",
  "graphify_root": "."
}
```

Set `PLAYWRIGHT_MCP_EXTENSION_TOKEN` in your environment before running — `attach_extension` requires it.

## Run

```powershell
python app.py
```

The target URL defaults to `http:example.com/` unless `TEST_CDP_URL` is set in the environment.

## Notes

- Chrome 153+: `--remote-debugging-port` is ignored for the default `User Data` dir; the CDP connection uses the websocket endpoint from `DevToolsActivePort`.
- App-Bound Encryption: copied Chrome profiles lose cookies — always use the real default profile so sessions survive.
- The CDP websocket endpoint is single-client; if a connect times out, wait then retry/reconnect.

## License

MIT. See [LICENSE](LICENSE).
