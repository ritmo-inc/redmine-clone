import os
import time
from playwright.sync_api import Page, expect

def test_login_simple(page: Page):
    """
    非常にシンプルなログインのテスト
    """
    # ホームページにアクセス
    page.goto("http://localhost:5000/")
    
    # ページ内容を確認
    page_content = page.content()
    
    # ページ内容をコンソールに出力して調査
    print(f"Page content: {page_content[:500]}...")  # 最初の500文字だけ表示
    
    # スクリーンショットを撮影
    page.screenshot(path="top_page.png")
    
    # ログインフォームが既に表示されているか確認
    email_input = page.locator("input[name='email']")
    
    # ログインフォームが表示されていればそのまま入力
    if email_input.is_visible():
        print("ログインフォームが表示されています。フォームに入力します。")
    else:
        # ナビゲーションバーの特定のログインリンクをクリック
        print("ログインフォームが表示されていません。ログインリンクを探します。")
        login_button = page.locator("a.btn.btn-outline-light[href='/login']").first
        
        if login_button.is_visible():
            print("ログインリンクが見つかりました。クリックします。")
            login_button.click()
        else:
            print("ログインリンクが見つかりません。HTML内容を確認します。")
            print(page_content)
    
    # ログインフォームに情報を入力
    page.fill("input[name='email']", "admin@example.com")
    page.fill("input[name='password']", "password")
    
    # ログインボタンをクリック
    login_submit = page.locator("button[type='submit']").first
    login_submit.click()
    
    # 画面キャプチャを取得
    page.screenshot(path="after_login.png")
    
    # ログイン後のページ内容を確認
    after_login_content = page.content()
    print(f"After login content: {after_login_content[:500]}...")