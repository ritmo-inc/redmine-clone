import os
import time
from playwright.sync_api import Page, expect

def test_timelog_features(page: Page):
    """
    時間記録機能のテスト
    """
    # ログイン処理
    page.goto("http://localhost:5000/")
    
    # ログインフォームに情報を入力
    page.fill("input[name='email']", "admin@example.com")
    page.fill("input[name='password']", "password")
    
    # ログインボタンをクリック
    login_submit = page.locator("button[type='submit']").first
    login_submit.click()
    
    # 直接タスク一覧ページに移動
    page.goto("http://localhost:5000/task")
    
    # タスク一覧ページのスクリーンショット
    page.screenshot(path="task_list_for_timelog.png")
    
    # タスク一覧テーブルの確認
    task_rows = page.locator("table.table tbody tr")
    
    if task_rows.count() > 0:
        print(f"時間記録を追加するタスクの数: {task_rows.count()}")
        
        # 最初のタスクを選択して詳細を表示
        first_task = task_rows.first.locator("td:nth-child(2) a")
        first_task_title = first_task.text_content()
        print(f"時間記録を追加するタスク: {first_task_title}")
        first_task.click()
        
        # タスク詳細ページのスクリーンショット
        page.screenshot(path="task_details_for_timelog.png")
        
        # 時間を記録するリンクをクリック
        timelog_link = page.locator("a:has-text('時間を記録')")
        
        if timelog_link.is_visible():
            print("時間記録リンクをクリックします")
            timelog_link.click()
            
            # 時間記録フォームのスクリーンショット
            page.screenshot(path="timelog_form.png")
            
            # 時間記録フォームの確認
            form_title = page.locator("h1:has-text('時間記録')")
            
            if form_title.is_visible():
                print("時間記録フォームが表示されています")
                
                # 時間を入力
                page.fill("input[name='hours']", "1.5")
                
                # コメントを入力
                page.fill("textarea[name='comment']", "この時間記録はPlaywrightテストにより自動的に作成されました。")
                
                # 入力後のフォームのスクリーンショット
                page.screenshot(path="timelog_form_filled.png")
                
                # 保存ボタンをクリック
                save_button = page.locator("button:has-text('保存')")
                save_button.click()
                
                # 時間記録後のタスク詳細ページのスクリーンショット
                page.screenshot(path="task_details_after_timelog.png")
                
                # 成功メッセージの確認
                success_message = page.locator(".alert-success")
                
                if success_message.is_visible():
                    print(f"成功メッセージ: {success_message.text_content()}")
                    
                    # 時間記録セクションが表示されているか確認
                    timelog_section = page.locator("h2:has-text('時間記録')")
                    
                    if timelog_section.is_visible():
                        print("時間記録セクションが表示されています")
                        
                        # 時間記録のテーブルが表示されているか確認
                        timelog_table = page.locator(".table:has-text('時間')")
                        
                        if timelog_table.is_visible():
                            print("時間記録テーブルが表示されています")
                            
                            # 記録した時間が表示されているか確認
                            hours_cell = page.locator("td:has-text('1.5')")
                            
                            if hours_cell.is_visible():
                                print("記録した時間（1.5時間）が表示されています")
                            else:
                                print("記録した時間が表示されていません")
                        else:
                            print("時間記録テーブルが表示されていません")
                    else:
                        print("時間記録セクションが表示されていません")
                else:
                    print("成功メッセージが表示されていません")
            else:
                print("時間記録フォームが表示されていません")
        else:
            print("時間記録リンクが見つかりません")
    else:
        print("時間記録を追加するタスクが見つかりません")
    
    # 時間記録一覧ページに移動
    page.goto("http://localhost:5000/timelog")
    
    # 時間記録一覧ページのスクリーンショット
    page.screenshot(path="timelog_list.png")
    
    # 時間記録一覧ページの確認
    page_title = page.locator("h1:has-text('時間記録')")
    
    if page_title.is_visible():
        print("時間記録一覧ページが表示されています")
        
        # 時間記録テーブルの確認
        timelog_table = page.locator("table.table")
        
        if timelog_table.is_visible():
            print("時間記録テーブルが表示されています")
            
            # 時間記録の数の確認
            timelog_rows = page.locator("table.table tbody tr")
            print(f"時間記録の数: {timelog_rows.count()}")
            
            if timelog_rows.count() > 0:
                print("時間記録が表示されています")
            else:
                print("時間記録が表示されていません")
        else:
            print("時間記録テーブルが表示されていません")
    else:
        print("時間記録一覧ページが表示されていません")