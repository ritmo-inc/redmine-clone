"""Test utilities and fixtures for task functionality."""

from typing import Optional

import pytest
from flask import Flask

from app import db
from app.models.project import Project
from app.models.task import Task, TaskStatus
from app.models.user import User


class TaskTestFactory:
    """タスクのテストデータを作成するファクトリークラス"""

    @staticmethod
    def create_test_task(
        title: str = "Test Task",
        description: str = "Test Description",
        user: Optional[User] = None,
        project: Optional[Project] = None,
    ) -> Task:
        """テスト用のタスクを作成"""
        task = Task()
        task.title = title
        task.description = description
        task.status_id = TaskStatus.TODO.value
        task.created_by = user.id if user else 1
        task.project_id = project.id if project else 1

        db.session.add(task)
        db.session.commit()
        return task

    @staticmethod
    def create_test_project(
        title: str = "Test Project", user: Optional[User] = None
    ) -> Project:
        """テスト用のプロジェクトを作成"""
        project = Project(title=title)
        project.description = "Test Project Description"
        project.status = "active"
        project.created_by = user.id if user else 1

        db.session.add(project)
        db.session.commit()
        return project


@pytest.fixture
def test_task(app: Flask, test_user: User) -> Task:
    """テスト用タスクのフィクスチャ"""
    with app.app_context():
        project = TaskTestFactory.create_test_project(user=test_user)
        return TaskTestFactory.create_test_task(user=test_user, project=project)


@pytest.fixture
def test_project(app: Flask, test_user: User) -> Project:
    """テスト用プロジェクトのフィクスチャ"""
    with app.app_context():
        return TaskTestFactory.create_test_project(user=test_user)
