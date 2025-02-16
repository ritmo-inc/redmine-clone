-- data.sql
-- Initial test data for development environment

-- Users
INSERT INTO user (name, email, password_hash, department, is_admin, is_active)
VALUES
    ('管理者', 'admin@example.com', 'pbkdf2:sha256:600000$dummyhash', '管理部', true, true),
    ('山田 太郎', 'user1@example.com', 'pbkdf2:sha256:600000$dummyhash', '開発部', false, true),
    ('鈴木 花子', 'user2@example.com', 'pbkdf2:sha256:600000$dummyhash', 'デザイン部', false, true);

-- Projects
INSERT INTO project (title, description, status, start_date, end_date)
VALUES
    ('顧客管理システムリニューアル', '既存の顧客管理システムを最新技術でリニューアル。Python/Flaskによるバックエンド刷新とUI/UX改善を行う。', 'active', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP + INTERVAL '90 days'),
    ('社内ポータルサイト開発', '従業員向け情報共有ポータルの新規開発。部署別の情報管理と文書管理機能の実装。', 'active', CURRENT_TIMESTAMP + INTERVAL '7 days', CURRENT_TIMESTAMP + INTERVAL '60 days'),
    ('モバイルアプリUI改善', '既存アプリのユーザビリティ向上プロジェクト。アクセシビリティ対応とパフォーマンス改善。', 'active', CURRENT_TIMESTAMP - INTERVAL '30 days', CURRENT_TIMESTAMP + INTERVAL '15 days');

-- Project Members
INSERT INTO project_members (project_id, user_id)
VALUES
    (1, 1), (1, 2),  -- 顧客管理システム: 管理者、山田
    (2, 1), (2, 3),  -- 社内ポータル: 管理者、鈴木
    (3, 3);          -- モバイルアプリ: 鈴木

-- Tasks
INSERT INTO task (title, content, project_id, status_id, priority_id, user_id, due_at, progress)
VALUES
    ('要件定義ドキュメント作成', '現行システムの課題分析と新システムの要件定義をまとめる', 1, 'COMPLETED', 'HIGH', 1, CURRENT_TIMESTAMP + INTERVAL '7 days', 100),
    ('データベース設計', '新システムのER図作成とテーブル定義書の作成', 1, 'IN_PROGRESS', 'HIGH', 2, CURRENT_TIMESTAMP + INTERVAL '14 days', 60),
    ('ワイヤーフレーム作成', '各画面のワイヤーフレームをFigmaで作成', 2, 'IN_PROGRESS', 'MEDIUM', 3, CURRENT_TIMESTAMP + INTERVAL '5 days', 40),
    ('アクセシビリティ監査', 'WCAG 2.1ガイドラインに基づく現状分析', 3, 'NOT_STARTED', 'HIGH', 3, CURRENT_TIMESTAMP + INTERVAL '7 days', 0);
