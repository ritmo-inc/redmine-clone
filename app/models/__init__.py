# create_app が from app import models でこのパッケージを読むと、ここに並べたモデルの表が
# db.metadata に載り、flask db migrate が見つけられる。モデルを足した Day に1行ずつ足す
from app.models.comment import Comment
from app.models.project import Project
from app.models.task import Task, TaskPriority, TaskStatus
from app.models.user import User
