# create_app() が最初に読み込み、そのあと環境変数と create_app(config_object=...) の値で上書きする
from datetime import timedelta


class Config:

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # ログインの有効期限
    PERMANENT_SESSION_LIFETIME = timedelta(days=1)
    # JavaScript からセッションの Cookie を読ませない・別サイトからの POST に Cookie を付けない
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    # アップロードされるリクエストの上限（16MB）
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
