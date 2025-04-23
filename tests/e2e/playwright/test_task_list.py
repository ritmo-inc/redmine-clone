import os
import time
from playwright.sync_api import Page, expect

def test_task_list(page: Page):
    """
    タスク一覧表示と詳細のテスト
    """
    # ログイン処理
    page.goto("http://localhost:5000/")
    
    # ログインフォームに情報を入力
    page.fill("input[name='email']", "admin@example.com")
    page.fill("input[name='password']", "password")
    
    # ログインボタンをクリック
    login_submit = page.locator("button[type='submit']").first
    login_submit.click()
    
    # ナビゲーションバーからタスクリンクをクリック
    task_link = page.locator("a:has-text('タスク')").first
    
    if task_link.is_visible():
        print("タスクリンクが見つかりました。クリックします。")
        task_link.click()
    else:
        print("タスクリンクが見つかりません。現在のページ内容を確認します。")
        print(page.content())
    
    # タスク一覧ページのスクリーンショットを撮影
    page.screenshot(path="task_list.png")
    
    # タスク一覧ページの確認
    page_title = page.locator("h1").first
    
    if page_title.is_visible():
        print(f"ページタイトル: {page_title.text_content()}")
        
        # タスク一覧テーブルの確認
        task_table = page.locator("table.table")
        
        if task_table.is_visible():
            print("タスク一覧テーブルが表示されています")
            
            # タスク数の確認
            task_rows = page.locator("table.table tbody tr")
            print(f"タスク数: {task_rows.count()}")
            
            if task_rows.count() > 0:
                # 最初のタスク名を取得
                first_task = task_rows.first.locator("td:nth-child(2)")
                print(f"最初のタスク: {first_task.text_content()}")
                
                # 最初のタスクの詳細ページへ移動
                first_task.locator("a").click()
                
                # タスク詳細ページのスクリーンショット
                page.screenshot(path="task_details.png")
                
                # タスク詳細ページの確認
                details_title = page.locator("h1").first
                print(f"タスク詳細タイトル: {details_title.text_content()}")
                
                # タスクの編集リンクを確認
                edit_link = page.locator("a:has-text('編集')")
                
                if edit_link.is_visible():
                    print("編集リンクが表示されています")
                else:
                    print("編集リンクが見つかりません")
                
                # タスクのステータス表示を確認
                status_badge = page.locator(".badge")
                
                if status_badge.is_visible():
                    print(f"ステータス: {status_badge.text_content()}")
                else:
                    print("ステータスバッジが見つかりません")
            else:
                print("タスクが見つかりません")
        else:
            print("タスク一覧テーブルが見つかりません")
    else:
        print("ページタイトルが見つかりません")