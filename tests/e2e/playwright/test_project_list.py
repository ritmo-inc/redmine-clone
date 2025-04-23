import os
import time
from playwright.sync_api import Page, expect

def test_project_list(page: Page):
    """
    プロジェクト一覧表示のテスト
    """
    # ログイン処理
    page.goto("http://localhost:5000/")
    
    # ログインフォームに情報を入力
    page.fill("input[name='email']", "admin@example.com")
    page.fill("input[name='password']", "password")
    
    # ログインボタンをクリック
    login_submit = page.locator("button[type='submit']").first
    login_submit.click()
    
    # ホームページのスクリーンショットを撮影
    page.screenshot(path="home_page.png")
    
    # ナビゲーションバーからプロジェクトリンクをクリック
    project_link = page.locator("a:has-text('プロジェクト')").first
    
    if project_link.is_visible():
        print("プロジェクトリンクが見つかりました。クリックします。")
        project_link.click()
    else:
        print("プロジェクトリンクが見つかりません。現在のページ内容を確認します。")
        print(page.content())
    
    # プロジェクト一覧ページのスクリーンショットを撮影
    page.screenshot(path="project_list.png")
    
    # プロジェクト一覧ページの確認
    page_title = page.locator("h1").first
    
    if page_title.is_visible():
        print(f"ページタイトル: {page_title.text_content()}")
        
        # プロジェクト一覧テーブルの確認
        project_table = page.locator("table.table")
        
        if project_table.is_visible():
            print("プロジェクト一覧テーブルが表示されています")
            
            # プロジェクト数の確認
            project_rows = page.locator("table.table tbody tr")
            print(f"プロジェクト数: {project_rows.count()}")
            
            if project_rows.count() > 0:
                # 最初のプロジェクト名を取得
                first_project = project_rows.first.locator("td").first
                print(f"最初のプロジェクト: {first_project.text_content()}")
                
                # 最初のプロジェクトの詳細ページへ移動
                first_project.locator("a").click()
                
                # プロジェクト詳細ページのスクリーンショット
                page.screenshot(path="project_details.png")
                
                # プロジェクト詳細ページの確認
                details_title = page.locator("h1").first
                print(f"プロジェクト詳細タイトル: {details_title.text_content()}")
            else:
                print("プロジェクトが見つかりません")
        else:
            print("プロジェクト一覧テーブルが見つかりません")
    else:
        print("ページタイトルが見つかりません")