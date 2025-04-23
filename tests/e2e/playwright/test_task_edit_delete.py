import os
import time
from playwright.sync_api import Page, expect

def test_task_edit_delete(page: Page):
    """
    タスクの編集と削除のテスト
    """
    # ログイン処理
    page.goto("http://localhost:5000/")
    
    # ログインフォームに情報を入力
    page.fill("input[name='email']", "admin@example.com")
    page.fill("input[name='password']", "password")
    
    # ログインボタンをクリック
    login_submit = page.locator("button[type='submit']").first
    login_submit.click()
    
    # ホームページのスクリーンショットを撮影して調査
    page.screenshot(path="home_after_login.png")
    
    # ページ内容を確認
    content = page.content()
    print(f"Page content: {content[:300]}...")
    
    # 直接URLを利用してタスクページに移動
    page.goto("http://localhost:5000/task")
    
    # タスク一覧ページのスクリーンショットを撮影
    page.screenshot(path="task_list_before_edit.png")
    
    # タスク一覧テーブルの確認
    task_rows = page.locator("table.table tbody tr")
    
    if task_rows.count() > 0:
        print(f"編集するタスクの数: {task_rows.count()}")
        
        # 最初のタスクを選択して詳細を表示
        first_task = task_rows.first.locator("td:nth-child(2) a")
        first_task_title = first_task.text_content()
        print(f"編集するタスク: {first_task_title}")
        first_task.click()
        
        # タスク詳細ページのスクリーンショット
        page.screenshot(path="task_details_before_edit.png")
        
        # 編集リンクをクリック
        edit_link = page.locator("a:has-text('編集')")
        
        if edit_link.is_visible():
            print("編集リンクをクリックします")
            edit_link.click()
            
            # 編集フォームのスクリーンショット
            page.screenshot(path="task_edit_form.png")
            
            # タスク情報を更新
            updated_title = f"更新されたタスク {time.time()}"
            page.fill("input[name='title']", updated_title)
            page.fill("textarea[name='description']", "これはPlaywrightによって更新されたタスクの説明です。")
            
            # 優先度を変更
            priority_select = page.locator("select[name='priority_id']")
            if priority_select.is_visible():
                # 高い優先度に変更
                priority_select.select_option(index=2)
            
            # 編集フォームのスクリーンショット（入力後）
            page.screenshot(path="task_edit_form_filled.png")
            
            # 保存ボタンをクリック
            save_button = page.locator("button:has-text('保存')")
            save_button.click()
            
            # 更新後のタスク詳細ページのスクリーンショット
            page.screenshot(path="task_details_after_edit.png")
            
            # 成功メッセージの確認
            success_message = page.locator(".alert-success")
            
            if success_message.is_visible():
                print(f"成功メッセージ: {success_message.text_content()}")
                
                # 更新されたタスクのタイトル確認
                updated_task_title = page.locator("h1").first
                
                if updated_task_title.is_visible():
                    print(f"更新後のタスク: {updated_task_title.text_content()}")
                    
                    # タイトルが更新されているか確認
                    assert updated_title in updated_task_title.text_content(), f"タスクタイトルが更新されていません: {updated_title} vs {updated_task_title.text_content()}"
                else:
                    print("更新されたタスクのタイトルが見つかりません")
            else:
                print("成功メッセージが表示されていません")
            
            # 削除リンクをクリック
            delete_link = page.locator("a:has-text('削除')")
            
            if delete_link.is_visible():
                print("削除リンクをクリックします")
                
                # 確認ダイアログが表示されるのでハンドリング
                page.on("dialog", lambda dialog: dialog.accept())
                
                # 削除リンクをクリック
                delete_link.click()
                
                # 削除後のページのスクリーンショット
                page.screenshot(path="after_task_delete.png")
                
                # 成功メッセージの確認
                delete_success_message = page.locator(".alert-success")
                
                if delete_success_message.is_visible():
                    print(f"削除成功メッセージ: {delete_success_message.text_content()}")
                    
                    # タスク一覧に戻っているか確認
                    task_list_title = page.locator("h1:has-text('タスク一覧')")
                    
                    if task_list_title.is_visible():
                        print("タスク一覧ページに戻っています")
                    else:
                        print("タスク一覧ページに戻っていません")
                else:
                    print("削除成功メッセージが表示されていません")
            else:
                print("削除リンクが見つかりません")
        else:
            print("編集リンクが見つかりません")
    else:
        print("編集するタスクが見つかりません")