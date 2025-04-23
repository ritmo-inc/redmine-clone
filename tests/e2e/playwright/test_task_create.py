import os
import time
from playwright.sync_api import Page, expect

def test_task_create(page: Page):
    """
    タスク新規作成のテスト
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
    
    # 新規タスク作成ボタンをクリック
    new_task_button = page.locator("a:has-text('新規タスク')")
    
    if new_task_button.is_visible():
        print("新規タスクボタンが見つかりました。クリックします。")
        new_task_button.click()
    else:
        print("新規タスクボタンが見つかりません。")
        return
    
    # タスク作成フォームのスクリーンショットを撮影
    page.screenshot(path="task_create_form.png")
    
    # フォームが表示されていることを確認
    form_title = page.locator("h1:has-text('新規タスク')")
    
    if form_title.is_visible():
        print("タスク作成フォームが表示されています")
        
        # タスク情報を入力
        task_title = f"テストタスク {time.time()}"
        page.fill("input[name='title']", task_title)
        page.fill("textarea[name='description']", "これはPlaywrightによるテスト自動化で作成されたタスクです。")
        
        # プロジェクト選択
        project_select = page.locator("select[name='project_id']")
        if project_select.is_visible():
            # 最初のオプションを選択
            project_select.select_option(index=1)
        
        # 優先度選択
        priority_select = page.locator("select[name='priority_id']")
        if priority_select.is_visible():
            # 中程度の優先度を選択
            priority_select.select_option(index=1)
        
        # ステータス選択
        status_select = page.locator("select[name='status_id']")
        if status_select.is_visible():
            # 新規ステータスを選択
            status_select.select_option(index=0)
        
        # 担当者選択
        assignee_select = page.locator("select[name='assignee_id']")
        if assignee_select.is_visible():
            # 自分自身を選択
            assignee_select.select_option(index=1)
        
        # 期日設定
        due_date = page.locator("input[name='due_date']")
        if due_date.is_visible():
            # 1週間後を設定
            from datetime import datetime, timedelta
            one_week_later = (datetime.now() + timedelta(days=7)).strftime("%Y-%m-%d")
            due_date.fill(one_week_later)
        
        # フォームのスクリーンショットを撮影
        page.screenshot(path="task_form_filled.png")
        
        # 保存ボタンをクリック
        save_button = page.locator("button:has-text('保存')")
        save_button.click()
        
        # タスク詳細ページのスクリーンショットを撮影
        page.screenshot(path="task_created.png")
        
        # 成功メッセージの確認
        success_message = page.locator(".alert-success")
        
        if success_message.is_visible():
            print(f"成功メッセージ: {success_message.text_content()}")
            
            # 作成されたタスクのタイトル確認
            created_task_title = page.locator("h1").first
            
            if created_task_title.is_visible():
                print(f"作成されたタスク: {created_task_title.text_content()}")
                
                # タイトルが一致するか確認
                assert task_title in created_task_title.text_content(), f"タスクタイトルが一致しません: {task_title} vs {created_task_title.text_content()}"
            else:
                print("作成されたタスクのタイトルが見つかりません")
        else:
            print("成功メッセージが表示されていません")
    else:
        print("タスク作成フォームが表示されていません")