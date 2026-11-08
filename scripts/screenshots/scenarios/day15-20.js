// 担当 b: Day 15〜20 のアプリ画面
const SS = 'material/30days-curriculum/screenshots/';

const USERS = `from app.models.user import User
hanako = User(name="はなこ", email="hanako@example.com")
hanako.set_password("aikotoba456")
taro = User(name="taro", email="taro@example.com")
taro.set_password("himitsu123")
db.session.add_all([hanako, taro])
db.session.flush()
`;
const HANAKO = ['hanako@example.com', 'aikotoba456'];
const TARO = ['taro@example.com', 'himitsu123'];

// Day 17 の Step 1 で入れたプロジェクト（hanako がメンバー、タスク 2 件・90 分と 45 分）
const D17 = USERS + `from app.models.project import Project
from app.models.task import Task, TaskStatus
p = Project(name="社内報の作成", description="11月号の記事を集める\\n<b>締め切り</b>は20日", creator=hanako)
p.add_member(hanako)
db.session.add(p)
db.session.add(Task(title="表紙の写真を選ぶ", project=p, creator=hanako, status=TaskStatus.DONE, time_spent=90))
db.session.add(Task(title="記事の割り付け", project=p, creator=hanako, time_spent=45))
`;

// Day 18: はなこが作った 2 つのプロジェクト（新しい順に 営業資料の整理 が上）
const D18 = USERS + `import time
from app.models.project import Project
a = Project(name="社内ポータルの改修", description="トップページとお知らせ欄を作り直す", status="active", created_by=hanako.id)
a.members.append(hanako)
db.session.add(a)
db.session.flush()
`;
const D18B = `time.sleep(1.1)
b = Project(name="営業資料の整理", description="", status="completed", created_by=hanako.id)
b.members.append(hanako)
db.session.add(b)
`;

// Day 19 の社内報（説明なし）と Day 19 のタスク
const SHANAIHO = USERS + `from app.models.project import Project
p = Project(name="社内報", description="", status="active", created_by=hanako.id)
p.members.append(hanako)
db.session.add(p)
db.session.flush()
`;
const TASK1 = (title, status) => `from datetime import datetime
from app.models.task import Task, TaskStatus
t = Task(title="${title}", description="見出しを3つ決める\\n<b>下書き</b>を共有する", status=TaskStatus.${status}, priority=3,
         project=p, creator=hanako, assignee=hanako, due_date=datetime(2026, 11, 13))
db.session.add(t)
`;

async function submit(page) {
  await Promise.all([page.waitForLoadState(), page.click('form.form-card button[type=submit]')]);
}

module.exports = [
  // ---- Day 15
  {
    out: SS + 'day15/profile.png', day: 15, size: [1100, 560], setup: USERS,
    run: async (page, h) => { await h.login(...HANAKO); await page.goto(h.url('/profile')); },
  },
  // ---- Day 16: taro が担当の「表紙を決める」1 件
  {
    out: SS + 'day16/profile-tasks.png', day: 16, size: [1100, 520],
    setup: USERS + `from datetime import datetime
from app.models.project import Project
from app.models.task import Task, TaskStatus
p = Project(name="社内報の作成", creator=taro)
t1 = Task(title="原稿を集める", project=p, creator=taro, assignee=hanako)
t2 = Task(title="表紙を決める", project=p, creator=taro, assignee=taro, due_date=datetime(2020, 1, 1), status=TaskStatus.DONE)
db.session.add_all([t1, t2])
`,
    run: async (page, h) => {
      await h.login(...TARO);
      await Promise.all([page.waitForLoadState(), page.click('nav >> text=taro')]);
    },
  },
  // ---- Day 17
  {
    out: SS + 'day17/list.png', day: 17, size: [1100, 560], setup: D17,
    run: async (page, h) => { await h.login(...HANAKO); await page.goto(h.url('/projects/')); },
  },
  {
    out: SS + 'day17/detail.png', day: 17, size: [1100, 560], setup: D17,
    run: async (page, h) => {
      await h.login(...HANAKO); await page.goto(h.url('/projects/'));
      await Promise.all([page.waitForLoadState(), page.click('text=社内報の作成')]);
    },
  },
  {
    out: SS + 'day17/denied.png', day: 17, size: [1100, 560], setup: D17,
    run: async (page, h) => { await h.login(...TARO); await page.goto(h.url('/projects/1/')); },
  },
  // ---- Day 18
  {
    out: SS + 'day18/list-buttons.png', day: 18, size: [1100, 520], setup: D18 + D18B,
    run: async (page, h) => { await h.login(...HANAKO); await page.goto(h.url('/projects/')); },
  },
  {
    out: SS + 'day18/project-new.png', day: 18, size: [1100, 520], setup: USERS,
    run: async (page, h) => {
      await h.login(...HANAKO); await page.goto(h.url('/projects/'));
      await Promise.all([page.waitForLoadState(), page.click('text=新規プロジェクト')]);
    },
  },
  {
    out: SS + 'day18/project-created.png', day: 18, size: [1100, 520], setup: USERS,
    run: async (page, h) => {
      await h.login(...HANAKO); await page.goto(h.url('/projects/create/'));
      await page.fill('input[name=name]', '社内ポータルの改修');
      await page.fill('textarea[name=description]', 'トップページとお知らせ欄を作り直す');
      await submit(page);
    },
  },
  {
    out: SS + 'day18/project-edit.png', day: 18, size: [1100, 520], setup: D18 + D18B,
    run: async (page, h) => {
      await h.login(...HANAKO); await page.goto(h.url('/projects/'));
      await Promise.all([page.waitForLoadState(), page.click('tr:has-text("社内ポータルの改修") >> text=編集')]);
    },
  },
  {
    out: SS + 'day18/project-deleted.png', day: 18, size: [1100, 520],
    setup: D18.replace('社内ポータルの改修', '社内ポータルの改修（第2期）') + D18B,
    run: async (page, h) => {
      await h.login(...HANAKO); await page.goto(h.url('/projects/'));
      page.once('dialog', (d) => d.accept());
      await Promise.all([page.waitForLoadState(), page.click('tr:has-text("営業資料の整理") >> button:has-text("削除")')]);
    },
  },
  // ---- Day 19
  {
    out: SS + 'day19/task-new.png', day: 19, size: [1100, 861], setup: SHANAIHO,
    run: async (page, h) => { await h.login(...HANAKO); await page.goto(h.url('/tasks/create/')); },
  },
  {
    out: SS + 'day19/no-project.png', day: 19, size: [1100, 760], setup: USERS,
    run: async (page, h) => { await h.login(...HANAKO); await page.goto(h.url('/tasks/create/')); },
  },
  {
    out: SS + 'day19/task-detail.png', day: 19, size: [1100, 760], setup: SHANAIHO,
    run: async (page, h) => {
      await h.login(...HANAKO); await page.goto(h.url('/tasks/create/'));
      await page.fill('input[name=title]', '11月号の原稿を書く');
      await page.fill('textarea[name=description]', '見出しを3つ決める\n<b>下書き</b>を共有する');
      await page.selectOption('select[name=priority]', '3');
      await page.selectOption('select[name=project_id]', { label: '社内報' });
      await page.selectOption('select[name=assignee_id]', { label: 'はなこ' });
      await page.fill('input[name=due_date]', '2026-11-13');
      await submit(page);
    },
  },
  // ---- Day 20
  {
    out: SS + 'day20/task-done.png', day: 20, size: [1100, 560], setup: SHANAIHO + TASK1('11月号の原稿を書く（初稿）', 'IN_PROGRESS'),
    run: async (page, h) => {
      await h.login(...HANAKO); await page.goto(h.url('/tasks/1/'));
      await Promise.all([page.waitForLoadState(), page.click('button:has-text("完了にする")')]);
    },
  },
  {
    out: SS + 'day20/task-edit.png', day: 20, size: [1100, 560], setup: SHANAIHO + TASK1('11月号の原稿を書く', 'TODO'),
    run: async (page, h) => { await h.login(...HANAKO); await page.goto(h.url('/tasks/1/edit/')); },
  },
  {
    out: SS + 'day20/task-buttons.png', day: 20, size: [1100, 560], setup: SHANAIHO + TASK1('11月号の原稿を書く', 'TODO'),
    run: async (page, h) => { await h.login(...HANAKO); await page.goto(h.url('/tasks/1/')); },
  },
  {
    out: SS + 'day20/task-updated.png', day: 20, size: [1100, 560], setup: SHANAIHO + TASK1('11月号の原稿を書く', 'TODO'),
    run: async (page, h) => {
      await h.login(...HANAKO); await page.goto(h.url('/tasks/1/'));
      await Promise.all([page.waitForLoadState(), page.click('a:has-text("編集")')]);
      await page.fill('input[name=title]', '11月号の原稿を書く（初稿）');
      await page.selectOption('select[name=status_id]', 'in_progress');
      await submit(page);
    },
  },
  {
    out: SS + 'day20/task-deleted.png', day: 20, size: [1100, 560], setup: SHANAIHO + TASK1('11月号の原稿を書く', 'TODO'),
    run: async (page, h) => {
      await h.login(...HANAKO); await page.goto(h.url('/tasks/create/'));
      await page.fill('input[name=title]', '消してみるタスク');
      await page.selectOption('select[name=project_id]', { label: '社内報' });
      await submit(page);
      page.once('dialog', (d) => d.accept());
      await Promise.all([page.waitForLoadState(), page.click('button:has-text("削除")')]);
    },
  },
];
