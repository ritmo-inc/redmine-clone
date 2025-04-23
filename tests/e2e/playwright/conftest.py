import pytest
import os
import tempfile
import subprocess
import time
import signal
import sys
from playwright.sync_api import Page, Browser, BrowserContext, sync_playwright

@pytest.fixture(scope="session")
def browser_context_args():
    """
    ブラウザの設定
    """
    return {
        "viewport": {
            "width": 1280,
            "height": 720,
        },
        "record_video_dir": "videos/",  # ビデオ録画を有効にする場合
    }

@pytest.fixture(scope="session")
def browser(browser_context_args):
    """
    ブラウザインスタンスを作成する
    """
    # テスト環境変数を設定
    os.environ["FLASK_ENV"] = "testing"
    os.environ["TESTING"] = "True"
    
    playwright = sync_playwright().start()
    browser = playwright.chromium.launch(headless=False)  # ヘッドレスモードをOFFにするとブラウザが表示される
    
    yield browser
    
    browser.close()
    playwright.stop()

@pytest.fixture
def page(browser):
    """
    新しいページを作成する
    """
    context = browser.new_context(**{
        "viewport": {"width": 1280, "height": 720},
        "record_video_dir": "videos/",  # ビデオ録画を有効にする場合
    })
    page = context.new_page()
    
    yield page
    
    page.close()
    context.close()