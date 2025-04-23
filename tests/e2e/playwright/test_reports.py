import os
import time
from playwright.sync_api import Page, expect

def test_reports(page: Page):
    """
    レポート機能のテスト
    """
    # ログイン処理
    page.goto("http://localhost:5000/")
    
    # ログインフォームに情報を入力
    page.fill("input[name='email']", "admin@example.com")
    page.fill("input[name='password']", "password")
    
    # ログインボタンをクリック
    login_submit = page.locator("button[type='submit']").first
    login_submit.click()
    
    # ホームページのナビゲーションを確認
    home_content = page.content()
    print(f"Home page content: {home_content[:300]}...")
    
    # レポートページに移動（URL直接指定）
    page.goto("http://localhost:5000/report")
    
    # レポートページのスクリーンショット
    page.screenshot(path="report_page.png")
    
    # レポートページのコンテンツを確認
    report_content = page.content()
    print(f"Report page content: {report_content[:300]}...")
    
    # レポートページの確認
    page_title = page.locator("h1")
    
    if page_title.is_visible():
        print(f"レポートページタイトル: {page_title.text_content()}")
        
        # レポートコンテンツの確認
        report_container = page.locator(".card, .chart-container, .report-section")
        
        if report_container.count() > 0:
            print(f"レポート要素の数: {report_container.count()}")
            
            # レポートの各セクションを確認
            for i in range(report_container.count()):
                section = report_container.nth(i)
                if section.is_visible():
                    heading = section.locator("h2, h3, h4, .card-header").first
                    if heading.is_visible():
                        print(f"レポートセクション {i+1}: {heading.text_content()}")
                    else:
                        print(f"レポートセクション {i+1}: 見出しなし")
                else:
                    print(f"レポートセクション {i+1} は表示されていません")
        else:
            print("レポート要素が見つかりません")
    else:
        print("レポートページのタイトルが見つかりません")
    
    # プロジェクト別レポートがあれば確認
    project_report_link = page.locator("a:has-text('プロジェクト別')")
    
    if project_report_link.is_visible():
        print("プロジェクト別レポートリンクをクリックします")
        project_report_link.click()
        
        # プロジェクト別レポートページのスクリーンショット
        page.screenshot(path="project_report.png")
        
        # プロジェクト別レポートの確認
        project_report_title = page.locator("h1, h2:has-text('プロジェクト別')")
        
        if project_report_title.is_visible():
            print(f"プロジェクト別レポートタイトル: {project_report_title.text_content()}")
            
            # プロジェクト別データの確認
            project_data = page.locator(".table, .chart-container")
            
            if project_data.is_visible():
                print("プロジェクト別データが表示されています")
            else:
                print("プロジェクト別データが表示されていません")
        else:
            print("プロジェクト別レポートのタイトルが見つかりません")
    else:
        print("プロジェクト別レポートリンクが見つかりません")