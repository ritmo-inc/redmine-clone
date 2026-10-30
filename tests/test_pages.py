"""全ての GET ページを、立場の違う3人で開いて壊れていないかを見る

TESTING では例外が 500 のページにならずにそのまま上がる。500 のハンドラを通った応答も拾えるよう、ステータスを厳密に見る。
テンプレートで存在しない変数・属性を参照した場合も、Jinja は黙って空文字にするので、
記録する Undefined に差し替えて0件であることを確かめる。
"""

import logging

import pytest
from jinja2 import make_logging_undefined

pytestmark = pytest.mark.day(20)  # 暫定（Phase 3.6 で確定）

SKIP_ENDPOINTS = {"static", "user.logout"}
# テストでは WTF_CSRF_ENABLED=False にしているので、FlaskForm に csrf_token 属性が無い。
# 本番の設定では存在するので、この1件だけは数えない。
IGNORED_UNDEFINED = ("has no attribute 'csrf_token'",)


class _Collect(logging.Handler):
    def __init__(self):
        super().__init__()
        self.messages = []

    def emit(self, record):
        self.messages.append(record.getMessage())


def _get_urls(app, scenario):
    ids = {
        "task_id": scenario.task_id,
        "project_id": scenario.project_id,
        "user_id": scenario.member_id,
        "comment_id": 1,
    }
    urls = []
    for rule in app.url_map.iter_rules():
        if "GET" not in rule.methods or rule.endpoint in SKIP_ENDPOINTS:
            continue
        url = rule.rule
        for key, value in ids.items():
            url = url.replace(f"<int:{key}>", str(value))
        assert "<" not in url, f"テストに id の割り当てが無い: {rule.rule}"
        urls.append(url)
    return urls + ["/search/?keyword=report", "/search/quick?q=report"]


@pytest.mark.parametrize("who", ["admin", "member", "outsider"])
def test_every_get_page_renders(app, client, scenario, who):
    from app import db
    from app.models.comment import Comment

    comment = Comment()
    comment.task_id = scenario.task_id
    comment.user_id = scenario.member_id
    comment.content = "hello"
    db.session.add(comment)
    db.session.commit()

    collect = _Collect()
    logger = logging.getLogger("tests.undefined")
    logger.addHandler(collect)
    app.jinja_env.undefined = make_logging_undefined(logger)
    try:
        scenario.login(client, who)
        problems = []
        for url in _get_urls(app, scenario):
            collect.messages.clear()
            response = client.get(url)
            undefined = [
                m for m in collect.messages if not m.endswith(IGNORED_UNDEFINED)
            ]
            if response.status_code >= 500 or undefined:
                problems.append((url, response.status_code, undefined))
        assert problems == []
    finally:
        logger.removeHandler(collect)
