// 担当 c: Day 21〜25。作者の手元の状態（hanako が 1 番、taro が 2 番、プロジェクト「社内報」）で撮る
const P = 'material/30days-curriculum/screenshots/';

// opts: taroMember（Day 22 で taro がメンバーになった後か）, taroAssignee（Day 22 で表紙の写真を選ぶを taro に任せた後か。既定は taroMember と同じ）, comments（[[user, content], ...]）, admin
function setup(opts = {}) {
  const { taroMember = false, comments = [], admin = false, printed = true } = opts;
  const taroAssignee = opts.taroAssignee ?? taroMember;
  let s = `from datetime import datetime, timedelta
from app.models.user import User
from app.models.project import Project
from app.models.task import Task, TaskStatus
hanako = User(name="hanako", email="hanako@example.com")
hanako.set_password("aikotoba456")
db.session.add(hanako)
db.session.flush()
taro = User(name="taro", email="taro@example.com")
taro.set_password("aikotoba456")
db.session.add(taro)
db.session.flush()
hanako.is_admin = ${admin ? 'True' : 'False'}
p = Project(name="社内報", created_by=hanako.id)
p.members.append(hanako)
${taroMember ? 'p.members.append(taro)' : ''}
db.session.add(p)
db.session.flush()
base = datetime.utcnow() - timedelta(minutes=10)
rows = [
    ("11月号の原稿を書く", "見出しを3つ決める\\n<b>下書き</b>を共有する", TaskStatus.TODO, 3, hanako, datetime(2026, 11, 13)),
    ("印刷所に入稿する", None, TaskStatus.${printed ? 'DONE' : 'TODO'}, 3, hanako, datetime(2026, 11, 20)),
    ("先月号の感想を集める", None, TaskStatus.DONE, 1, hanako, None),
    ("表紙の写真を選ぶ", "春の原稿と並べて選ぶ", TaskStatus.IN_PROGRESS, 2, ${taroAssignee ? 'taro' : 'hanako'}, datetime(2026, 11, 16)),
]
for i, (title, desc, st, pr, who, due) in enumerate(rows):
    t = Task(title=title, description=desc, status=st, priority=pr, project_id=p.id,
             assignee_id=who.id, created_by=hanako.id, due_date=due, time_spent=0,
             created_at=base + timedelta(minutes=i), updated_at=base + timedelta(minutes=i))
    db.session.add(t)
db.session.flush()
`;
  if (comments.length) {
    s += `from app.models.comment import Comment
task1 = db.session.get(Task, 1)
`;
    for (const [who, content] of comments) {
      s += `db.session.add(Comment(content=${JSON.stringify(content)}, task=task1, user=${who}))\ndb.session.flush()\n`;
    }
  }
  return s;
}

const hanako = (h) => h.login('hanako@example.com', 'aikotoba456');
const taro = (h) => h.login('taro@example.com', 'aikotoba456');
const C1 = ['hanako', '見出し案を3つ書きました'];
// ブラウザのフォームは改行を CRLF で送るので、画面から投稿したときと同じ形で入れる
const C2 = ['hanako', '1行目です\r\n2行目に <b>太字</b> と書きました'];
const C3 = ['taro', '表紙の写真はこちらで用意します'];

module.exports = [
  // ---- Day 21 ----
  { out: P + 'day21/task-list.png', day: 21, size: [1200, 760], setup: setup({ printed: false }),
    run: async (page, h) => { await hanako(h); await page.goto(h.url('/tasks/')); } },
  { out: P + 'day21/task-filter.png', day: 21, size: [1200, 760], setup: setup({ printed: false }),
    run: async (page, h) => {
      await hanako(h); await page.goto(h.url('/tasks/'));
      await page.fill('input[name=keyword]', '原稿');
      await Promise.all([page.waitForURL(/keyword=/), page.click('form.filter-bar button[type=submit]')]);
    } },
  { out: P + 'day21/bulk-complete.png', day: 21, size: [1200, 760], setup: setup({ printed: false }),
    run: async (page, h) => {
      await hanako(h); await page.goto(h.url('/tasks/'));
      await page.check('input[name=task_ids][value="2"]');
      await page.check('input[name=task_ids][value="3"]');
      await Promise.all([page.waitForNavigation(), page.click('button:has-text("選んだタスクを完了にする")')]);
    } },
  { out: P + 'day21/my-tasks.png', day: 21, size: [1200, 760],
    setup: setup(),
    run: async (page, h) => { await hanako(h); await page.goto(h.url('/tasks/my_tasks/')); } },
  // ---- Day 22 ----
  { out: P + 'day22/members.png', day: 22, size: [1100, 560], setup: setup(),
    run: async (page, h) => { await hanako(h); await page.goto(h.url('/projects/1/members/')); } },
  { out: P + 'day22/member-added.png', day: 22, size: [1100, 560], setup: setup(),
    run: async (page, h) => {
      await hanako(h); await page.goto(h.url('/projects/1/members/'));
      await Promise.all([page.waitForNavigation(), page.click('form.form-card [type=submit]')]);
    } },
  { out: P + 'day22/members-full.png', day: 22, size: [1100, 560], setup: setup({ taroMember: true }),
    run: async (page, h) => { await hanako(h); await page.goto(h.url('/projects/1/members/')); } },
  { out: P + 'day22/members-as-taro.png', day: 22, size: [1100, 560], setup: setup({ taroMember: true }),
    run: async (page, h) => { await taro(h); await page.goto(h.url('/projects/1/members/')); } },
  { out: P + 'day22/project-detail.png', day: 22, size: [1100, 760], setup: setup(),
    run: async (page, h) => { await hanako(h); await page.goto(h.url('/projects/1/')); } },
  { out: P + 'day22/task-new-cancel.png', day: 22, size: [1100, 560], setup: setup({ taroMember: true }),
    run: async (page, h) => {
      await hanako(h); await page.goto(h.url('/tasks/create/'));
      await page.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight));
      await page.waitForTimeout(300);
    } },
  // ---- Day 23 ----
  { out: P + 'day23/task-detail.png', day: 23, size: [1200, 760], setup: setup({ taroMember: true, comments: [C1] }),
    run: async (page, h) => { await hanako(h); await page.goto(h.url('/tasks/1/')); } },
  // ---- Day 24 ----
  { out: P + 'day24/comment-posted.png', day: 24, size: [1280, 1100], setup: setup({ taroMember: true, comments: [C1] }),
    run: async (page, h) => {
      await hanako(h); await page.goto(h.url('/tasks/1/'));
      await page.fill('textarea[name=content]', '1行目です\n2行目に <b>太字</b> と書きました');
      await Promise.all([page.waitForNavigation(), page.click('button:has-text("コメント投稿")')]);
    } },
  { out: P + 'day24/comment-edit.png', day: 24, size: [1280, 600], setup: setup({ taroMember: true, comments: [C1, C2] }),
    run: async (page, h) => { await hanako(h); await page.goto(h.url('/comments/2/edit')); } },
  { out: P + 'day24/comment-denied.png', day: 24, size: [1100, 560], setup: setup({ taroMember: true, comments: [C1, C2, C3] }),
    run: async (page, h) => { await taro(h); await page.goto(h.url('/comments/1/edit')); } },
  // ---- Day 25 ----
  { out: P + 'day25/users-denied.png', day: 25, size: [1100, 560], setup: setup({ taroMember: true }),
    run: async (page, h) => { await hanako(h); await page.goto(h.url('/users')); } },
  { out: P + 'day25/users-list.png', day: 25, size: [1100, 560], setup: setup({ taroMember: true, admin: true }),
    run: async (page, h) => { await hanako(h); await page.goto(h.url('/users')); } },
  { out: P + 'day25/users-filter.png', day: 25, size: [1100, 560], setup: setup({ taroMember: true, admin: true }),
    run: async (page, h) => {
      await hanako(h); await page.goto(h.url('/users'));
      await page.fill('input[name=keyword]', 'taro');
      await Promise.all([page.waitForURL(/keyword=taro/), page.click('button:has-text("絞り込む")')]);
    } },
  { out: P + 'day25/user-detail.png', day: 25, size: [1100, 560], setup: setup({ taroMember: true, admin: true }),
    run: async (page, h) => { await hanako(h); await page.goto(h.url('/user/2')); } },
  { out: P + 'day25/user-edit-dup.png', day: 25, size: [1100, 560], setup: setup({ taroMember: true, admin: true }),
    run: async (page, h) => {
      await hanako(h); await page.goto(h.url('/user/2/edit'));
      await page.fill('input[name=email]', 'hanako@example.com');
      await Promise.all([page.waitForNavigation(), page.click('button:has-text("更新")')]);
    } },
  { out: P + 'day25/nav-admin.png', day: 25, size: [1100, 560], setup: setup({ taroMember: true, admin: true }),
    run: async (page, h) => { await hanako(h); await page.goto(h.url('/')); } },
  { out: P + 'day25/nav-taro.png', day: 25, size: [1100, 560], setup: setup({ taroMember: true, admin: true }),
    run: async (page, h) => { await taro(h); } },
  { out: P + 'day25/edit-403.png', day: 25, size: [1100, 560], setup: setup({ taroMember: true, admin: true }),
    run: async (page, h) => { await taro(h); await page.goto(h.url('/user/1/edit')); } },
];
