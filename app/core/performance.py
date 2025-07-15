"""
システム監視とパフォーマンス最適化機能

アプリケーションのパフォーマンス監視、最適化、エラーハンドリングを提供します。
"""

import functools
import time
from datetime import datetime

import psutil
from flask import current_app, g, request
from sqlalchemy import event
from sqlalchemy.engine import Engine


class PerformanceMonitor:
    """パフォーマンス監視クラス"""

    def __init__(self):
        self.query_count = 0
        self.slow_queries = []
        self.request_start_time = None

    def start_request(self):
        """リクエスト開始時の処理"""
        self.request_start_time = time.time()
        self.query_count = 0
        self.slow_queries = []

    def end_request(self, response=None):
        """リクエスト終了時の処理"""
        if self.request_start_time:
            duration = time.time() - self.request_start_time

            # 遅いリクエストを警告（閾値を1.5秒に下げて早期発見）
            if duration > 1.5:
                current_app.logger.warning(
                    f"Slow request: {request.path} took {duration:.2f}s"
                )

            # クエリ数が多い場合を警告（閾値を8に下げて改善）
            if self.query_count > 8:
                current_app.logger.warning(
                    f"Many queries: {request.path} executed {self.query_count} queries"
                )

            # 非常に遅いリクエストは ERROR レベル
            if duration > 5.0:
                current_app.logger.error(
                    f"Very slow request: {request.path} took {duration:.2f}s "
                    f"with {self.query_count} queries"
                )

    def log_query(self, query, duration):
        """クエリ実行をログに記録"""
        self.query_count += 1

        # 遅いクエリを記録（100ms以上）
        if duration > 0.1:
            self.slow_queries.append(
                {"query": str(query)[:200], "duration": duration}  # 最初の200文字のみ
            )

            current_app.logger.warning(
                f"Slow query ({duration:.3f}s): {str(query)[:100]}..."
            )


# グローバルインスタンス
performance_monitor = PerformanceMonitor()


@event.listens_for(Engine, "before_cursor_execute")
def receive_before_cursor_execute(
    conn, cursor, statement, parameters, context, executemany
):
    """SQL実行前の処理"""
    context._query_start_time = time.time()


@event.listens_for(Engine, "after_cursor_execute")
def receive_after_cursor_execute(
    conn, cursor, statement, parameters, context, executemany
):
    """SQL実行後の処理"""
    total = time.time() - context._query_start_time
    performance_monitor.log_query(statement, total)


def performance_monitor_middleware(app):
    """パフォーマンス監視ミドルウェア"""

    @app.before_request
    def before_request():
        g.start_time = time.time()
        performance_monitor.start_request()

    @app.after_request
    def after_request(response):
        performance_monitor.end_request(response)

        # レスポンスヘッダーにパフォーマンス情報を追加
        if hasattr(g, "start_time"):
            duration = time.time() - g.start_time
            response.headers["X-Response-Time"] = f"{duration:.3f}s"
            response.headers["X-Query-Count"] = str(performance_monitor.query_count)

        return response

    return app


class SystemMonitor:
    """システムリソース監視"""

    @staticmethod
    def get_system_stats():
        """システム統計情報を取得"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage("/")

            return {
                "cpu_percent": cpu_percent,
                "memory_percent": memory.percent,
                "memory_total": memory.total,
                "memory_used": memory.used,
                "disk_percent": disk.percent,
                "disk_total": disk.total,
                "disk_used": disk.used,
                "timestamp": datetime.utcnow().isoformat(),
            }
        except Exception as e:
            current_app.logger.error(f"Failed to get system stats: {e}")
            return None

    @staticmethod
    def check_resource_limits():
        """リソース制限をチェック"""
        stats = SystemMonitor.get_system_stats()
        if not stats:
            return

        warnings = []

        if stats["cpu_percent"] > 80:
            warnings.append(f"High CPU usage: {stats['cpu_percent']:.1f}%")

        if stats["memory_percent"] > 85:
            warnings.append(f"High memory usage: {stats['memory_percent']:.1f}%")

        if stats["disk_percent"] > 90:
            warnings.append(f"High disk usage: {stats['disk_percent']:.1f}%")

        for warning in warnings:
            current_app.logger.warning(f"RESOURCE WARNING: {warning}")


def cache_result(expire_seconds=300):
    """結果をキャッシュするデコレータ"""

    def decorator(func):
        cache: dict = {}

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # キャッシュキーを生成
            cache_key = (
                f"{func.__name__}:{hash(str(args) + str(sorted(kwargs.items())))}"
            )

            # キャッシュから取得を試行
            if cache_key in cache:
                result, timestamp = cache[cache_key]
                if time.time() - timestamp < expire_seconds:
                    return result

            # キャッシュがない場合は実行
            result = func(*args, **kwargs)
            cache[cache_key] = (result, time.time())

            # 古いキャッシュエントリを削除
            current_time = time.time()
            expired_keys = [
                key
                for key, (_, timestamp) in cache.items()
                if current_time - timestamp >= expire_seconds
            ]
            for key in expired_keys:
                del cache[key]

            return result

        return wrapper

    return decorator


class DatabaseOptimizer:
    """データベース最適化"""

    @staticmethod
    def optimize_query_with_pagination(query, page=1, per_page=20):
        """ページネーション付きクエリ最適化"""
        try:
            total = query.count()
            offset = (page - 1) * per_page
            items = query.offset(offset).limit(per_page).all()

            return {
                "items": items,
                "total": total,
                "page": page,
                "per_page": per_page,
                "pages": (total + per_page - 1) // per_page,
            }
        except Exception as e:
            current_app.logger.error(f"Query optimization error: {e}")
            return {
                "items": [],
                "total": 0,
                "page": page,
                "per_page": per_page,
                "pages": 0,
            }

    @staticmethod
    def bulk_insert_optimized(model_class, data_list, batch_size=1000):
        """一括挿入の最適化"""
        from app import db

        try:
            total_inserted = 0

            for i in range(0, len(data_list), batch_size):
                batch = data_list[i : i + batch_size]

                # バッチ挿入
                db.session.bulk_insert_mappings(model_class, batch)
                db.session.commit()

                total_inserted += len(batch)
                current_app.logger.info(f"Bulk inserted {len(batch)} records")

            return total_inserted

        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Bulk insert error: {e}")
            raise


def measure_execution_time(func):
    """関数の実行時間を測定するデコレータ"""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()

        duration = end_time - start_time
        current_app.logger.info(f"Function {func.__name__} executed in {duration:.3f}s")

        return result

    return wrapper
