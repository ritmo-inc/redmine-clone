// 担当 d: Day 26〜30 と Day 1 の完成品の画面
const SS = 'material/30days-curriculum/screenshots/';

// 共通の python。tasks は [title, project, assignee, status, priority, due, minutes, description] の並び
function setup({ users = ['hanako', 'taro'], admin = ['hanako'], projects = [['社内報', null, ['hanako', 'taro']]], tasks = [], comments = [], extra = '' }) {
  return `null = None
from datetime import datetime, timedelta
from app.models.user import User
from app.models.project import Project
from app.models.task import Task, TaskStatus
U = {}
for n in ${JSON.stringify(users)}:
    u = User(name=n, email=n + "@example.com")
    u.set_password("himitsu123")
    u.is_admin = n in ${JSON.stringify(admin)}
    db.session.add(u); U[n] = u
db.session.flush()
P = {}
for name, desc, members in ${JSON.stringify(projects)}:
    p = Project(name=name, description=desc, status="active", created_by=U[members[0]].id)
    for m in members:
        p.members.append(U[m])
    db.session.add(p); P[name] = p
db.session.flush()
T = {}
ST = {"todo": TaskStatus.TODO, "doing": TaskStatus.IN_PROGRESS, "done": TaskStatus.DONE}
for row in ${JSON.stringify(tasks)}:
    title, proj, who, st, pr, due, mins, desc = row[:8]
    t = Task(title=title, project_id=P[proj].id, assignee_id=U[who].id if who else None,
             created_by=P[proj].created_by, status=ST[st], priority=pr,
             due_date=datetime.strptime(due, "%Y-%m-%d") if due else None, time_spent=mins)
    if desc:
        t.description = desc
    if len(row) > 8 and row[8] is not None:
        t.created_at = datetime.utcnow() - timedelta(days=row[8])
        t.updated_at = t.created_at
    db.session.add(t); T[title] = t
db.session.flush()
if ${comments.length ? 'True' : 'False'}:
    from app.models.comment import Comment
    for i, (title, who, text) in enumerate(${JSON.stringify(comments)}):
        at = datetime.now() - timedelta(minutes=12 - i * 4)
        db.session.add(Comment(task_id=T[title].id, user_id=U[who].id, content=text, created_at=at, updated_at=at))
${extra}
`;
}

const H = 'hanako@example.com';
const PW = 'himitsu123';
const ON = '11月号の原稿を書く';

// ---------- Day 26 ----------
const d26 = (status, mins) => setup({
  tasks: [
    [ON, '社内報', 'hanako', status, 3, '2026-11-10', mins, null],
    ['表紙の写真を選ぶ', '社内報', 'taro', 'doing', 2, '2026-11-07', 0, null],
    ['印刷所に入稿する', '社内報', 'hanako', 'doing', 3, '2026-11-20', 0, null],
  ],
});

// ---------- Day 27 ----------
const d27 = setup({
  tasks: [
    [ON, '社内報', 'hanako', 'doing', 3, '2026-11-20', 0, null],
    ['表紙の写真を選ぶ', '社内報', 'taro', 'doing', 2, '2026-11-15', 0, '11月号の原稿に合う写真を選ぶ'],
    ['先月号の感想を集める', '社内報', 'hanako', 'done', 1, '2026-11-03', 0, null],
    ['印刷所に入稿する', '社内報', 'hanako', 'doing', 3, '2026-11-25', 0, null],
    ['Web版の目次を作る', '社内報', 'hanako', 'todo', 2, '2026-11-30', 0, null],
  ],
});

// ---------- Day 28 ----------
const d28 = setup({
  projects: [['社内報', null, ['hanako', 'taro']], ['新人歓迎会', null, ['hanako']]],
  tasks: [
    ['先月号の感想を集める', '社内報', 'hanako', 'done', 1, '2026-11-03', 0, null],
    ['会場を予約する', '新人歓迎会', 'hanako', 'done', 2, '2026-11-05', 0, null],
    [ON, '社内報', 'hanako', 'doing', 3, '2026-11-10', 0, null],
    ['案内のメールを送る', '新人歓迎会', 'hanako', 'todo', 2, '2026-11-12', 0, null],
    ['印刷所に入稿する', '社内報', 'hanako', 'doing', 3, '2026-11-20', 0, null],
    ['表紙の写真を選ぶ', '社内報', 'taro', 'doing', 2, '2026-11-15', 0, null],
  ],
});

// ---------- Day 29 ----------
const d29 = (insatsu) => setup({
  tasks: [
    [ON, '社内報', 'hanako', 'todo', 3, '2026-11-10', 90, null],
    ['先月号の感想を集める', '社内報', 'hanako', 'done', 1, '2026-11-03', 0, null],
    ['印刷所に入稿する', '社内報', 'hanako', insatsu, 3, '2026-11-20', 0, null],
    ['表紙の写真を選ぶ', '社内報', 'taro', 'doing', 2, '2026-11-07', 0, null],
  ],
});

// ---------- Day 30 ----------
const d30 = setup({
  tasks: [
    ['表紙の写真を選ぶ', '社内報', 'taro', 'doing', 2, '2026-11-12', 90, null],
    ['先月号の感想を集める', '社内報', 'hanako', 'done', 1, '2026-11-03', 0, null],
    ['印刷所に入稿する', '社内報', 'hanako', 'todo', 3, '2026-11-20', 0, null],
    [ON, '社内報', 'hanako', 'todo', 3, '2026-11-10', 0, null],
  ],
  comments: [['表紙の写真を選ぶ', 'hanako', '11月号は12ページの予定です'], ['表紙の写真を選ぶ', 'taro', '写真の候補を3枚に絞りました']],
});
const d30prod = setup({
  users: ['sakura'], admin: [],
  projects: [['引っ越しの準備', null, ['sakura']]],
  tasks: [['段ボールを20箱もらう', '引っ越しの準備', 'sakura', 'todo', 2, null, 30, null]],
  comments: [['段ボールを20箱もらう', 'sakura', '近所のスーパーに聞いてみる']],
});

// ---------- Day 1 の完成品 ----------
const tour = setup({
  users: ['hanako', 'taro', 'sakura', 'jiro', 'yuki'],
  projects: [
    ['社内報', '毎月の社内報を企画から入稿まで進める', ['hanako', 'taro', 'sakura', 'jiro']],
    ['新人歓迎会', '4月に入った新人を迎える会を開く', ['hanako', 'taro', 'sakura']],
  ],
  tasks: [
    // title, project, who, status, priority, due, minutes, desc, 何日前に作ったか
    [ON, '社内報', 'hanako', 'doing', 3, '2026-11-10', 150, '特集は「秋の社内イベント」。4ページ分の原稿を書く', 2],
    ['表紙の写真を選ぶ', '社内報', 'taro', 'doing', 2, '2026-11-12', 90, '11月号の原稿に合う写真を候補から選ぶ', 7],
    ['印刷所に入稿する', '社内報', 'hanako', 'todo', 3, '2026-11-20', 0, null, 8],
    ['Web版の目次を作る', '社内報', 'sakura', 'todo', 2, '2026-11-25', 0, null, 9],
    ['先月号の感想を集める', '社内報', 'jiro', 'done', 1, '2026-11-03', 60, null, 9],
    ['社員インタビューの日程を決める', '社内報', 'hanako', 'done', 2, '2026-11-06', 45, null, 10],
    ['会場を予約する', '新人歓迎会', 'hanako', 'done', 3, '2026-11-05', 30, null, 12],
    ['案内のメールを送る', '新人歓迎会', 'hanako', 'doing', 2, '2026-11-13', 20, null, 8],
    ['出欠を集める', '新人歓迎会', 'taro', 'doing', 2, '2026-11-14', 15, null, 2],
    ['乾杯のあいさつを頼む', '新人歓迎会', 'sakura', 'todo', 1, '2026-11-18', 0, null, 10],
    ['編集会議の議事録をまとめる', '社内報', 'hanako', 'done', 1, '2026-11-04', 40, null, 9],
  ],
  comments: [
    ['表紙の写真を選ぶ', 'hanako', '11月号は12ページの予定です。表紙は縦長の写真が合いそうです'],
    ['表紙の写真を選ぶ', 'taro', '写真の候補を3枚に絞りました。紅葉の写真がいちばん明るく見えます'],
    ['表紙の写真を選ぶ', 'sakura', 'Web版の目次にも同じ写真を使います'],
  ],
  // 「完了」にした日を今週にそろえる（今週のレポートの「完了したタスク」に入る）
  extra: `for title in ["社員インタビューの日程を決める", "会場を予約する", "編集会議の議事録をまとめる"]:
    T[title].updated_at = datetime.utcnow() - timedelta(hours=5)
`,
});

const login = (h, who = H) => h.login(who, PW);

module.exports = [
  // Day 26
  { out: SS + 'day26/timer-running.png', day: 26, size: [1100, 937], setup: d26('todo', 120),
    run: async (page, h) => { await login(h); await page.goto(h.url('/tasks/1/')); await Promise.all([page.waitForLoadState(), page.click('button:has-text("開始")')]); } },
  { out: SS + 'day26/time-tracking.png', day: 26, size: [1100, 520], setup: d26('todo', 0),
    run: async (page, h) => { await login(h); await page.goto(h.url('/tasks/1/time-tracking')); } },
  { out: SS + 'day26/recorded-hours.png', day: 26, size: [1100, 850], setup: d26('todo', 0),
    run: async (page, h) => { await login(h); await page.goto(h.url('/tasks/1/time-tracking')); await page.fill('input[name=hours]', '1.5'); await Promise.all([page.waitForLoadState(), page.click('button:has-text("作業時間を記録")')]); } },
  { out: SS + 'day26/detail-time.png', day: 26, size: [1100, 855], setup: d26('todo', 120),
    run: async (page, h) => { await login(h); await page.goto(h.url('/tasks/1/')); } },
  { out: SS + 'day26/task1-stopped.png', day: 26, size: [1100, 855], setup: d26('doing', 151),
    run: async (page, h) => { await login(h); await page.goto(h.url('/tasks/1/')); } },
  // Day 27
  { out: SS + 'day27/search-keyword.png', day: 27, size: [1280, 760], setup: d27,
    run: async (page, h) => { await login(h); await page.goto(h.url('/search/')); await page.fill('input[name=keyword]', '原稿'); await Promise.all([page.waitForLoadState(), page.click('main button[type=submit], .page button[type=submit]')]); } },
  { out: SS + 'day27/search-form.png', day: 27, size: [1280, 760], setup: d27,
    run: async (page, h) => { await login(h); await page.goto(h.url('/search/')); } },
  { out: SS + 'day27/search-case.png', day: 27, size: [1280, 760], setup: d27,
    run: async (page, h) => { await login(h); await page.goto(h.url('/search/')); await page.fill('input[name=keyword]', 'WEB'); await Promise.all([page.waitForLoadState(), page.click('main button[type=submit], .page button[type=submit]')]); } },
  { out: SS + 'day27/search-invalid.png', day: 27, size: [1280, 760], setup: d27,
    run: async (page, h) => { await login(h); await page.goto(h.url('/search/?status=xyz')); } },
  // Day 28
  { out: SS + 'day28/dashboard-hanako.png', day: 28, size: [1100, 620], setup: d28,
    run: async (page, h) => { await login(h); await page.goto(h.url('/dashboard/')); } },
  { out: SS + 'day28/dashboard-taro.png', day: 28, size: [1100, 440], setup: d28,
    run: async (page, h) => { await login(h, 'taro@example.com'); await page.goto(h.url('/dashboard/')); } },
  // Day 29
  { out: SS + 'day29/report.png', day: 29, size: [1100, 520], setup: d29('todo'),
    run: async (page, h) => { await login(h); await page.goto(h.url('/report/')); } },
  { out: SS + 'day29/report-after.png', day: 29, size: [1100, 520], setup: d29('done'),
    run: async (page, h) => { await login(h); await page.goto(h.url('/report/')); } },
  { out: SS + 'day29/weekly.png', day: 29, size: [1100, 520], setup: d29('todo'),
    run: async (page, h) => { await login(h); await page.goto(h.url('/report/weekly')); } },
  { out: SS + 'day29/nav.png', day: 29, size: [1100, 70], setup: d29('todo'),
    run: async (page, h) => { await login(h); await page.goto(h.url('/')); } },
  { out: SS + 'day29/search.png', day: 29, size: [1100, 520], setup: d29('todo'),
    run: async (page, h) => { await login(h); await page.goto(h.url('/')); await page.fill('nav input[name=keyword]', '原稿'); await Promise.all([page.waitForLoadState(), page.press('nav input[name=keyword]', 'Enter')]); } },
  // Day 30
  { out: SS + 'day30/project-detail.png', day: 30, size: [1100, 634], setup: d30,
    run: async (page, h) => { await login(h); await page.goto(h.url('/projects/1/')); } },
  { out: SS + 'day30/task-detail.png', day: 30, size: [1100, 959], setup: d30,
    run: async (page, h) => { await login(h); await page.goto(h.url('/tasks/1/')); } },
  { out: SS + 'day30/prod-task.png', day: 30, size: [1100, 969], setup: d30prod,
    run: async (page, h) => { await login(h, 'sakura@example.com'); await page.goto(h.url('/tasks/1/')); await Promise.all([page.waitForLoadState(), page.click('button:has-text("完了にする")')]); } },
  // Day 1 の完成品の案内
  { out: SS + 'day01/tour-dashboard.png', day: 30, size: [1280, 800], setup: tour,
    run: async (page, h) => { await login(h); await page.goto(h.url('/dashboard/')); } },
  { out: SS + 'day01/tour-project-detail.png', day: 30, size: [1280, 800], setup: tour,
    run: async (page, h) => { await login(h); await page.goto(h.url('/projects/1/')); } },
  { out: SS + 'day01/tour-task-detail.png', day: 30, size: [1280, 800], fullPage: true, setup: tour,
    run: async (page, h) => { await login(h); await page.goto(h.url('/tasks/2/')); } },
  { out: SS + 'day01/tour-members.png', day: 30, size: [1280, 800], setup: tour,
    run: async (page, h) => { await login(h); await page.goto(h.url('/projects/1/members/')); } },
  { out: SS + 'day01/tour-tasks.png', day: 30, size: [1280, 800], setup: tour,
    run: async (page, h) => { await login(h); await page.goto(h.url('/tasks/')); } },
  { out: SS + 'day01/tour-weekly.png', day: 30, size: [1280, 800], setup: tour,
    run: async (page, h) => { await login(h); await page.goto(h.url('/report/weekly')); } },
  // Day 30 Step 3: tokens.css を青緑にした別のコピーのフォルダで撮る（scen/d-shoot.js でだけ撮れる）
  { out: SS + 'day30/restyled.png', day: 30, size: [1100, 620], setup: tour,
    patch: [['app/static/tokens.css', '--rc-accent: #dc2626;', '--rc-accent: #0f766e;'], ['app/static/tokens.css', '--rc-accent-hover: #b91c1c;', '--rc-accent-hover: #115e59;'],
      ['app/static/tokens.css', '--rc-accent-soft: #fef2f2;', '--rc-accent-soft: #f0fdfa;'], ['app/static/tokens.css', '--rc-accent-border: #fecaca;', '--rc-accent-border: #99f6e4;']],
    run: async (page, h) => { await login(h); await page.goto(h.url('/dashboard/')); } },
];
