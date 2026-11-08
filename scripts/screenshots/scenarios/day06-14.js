const D = 'material/30days-curriculum/screenshots/';
const W = 1100;

const user = (name, email, pw) => `u = User(name=${JSON.stringify(name)}, email=${JSON.stringify(email)})
u.set_password(${JSON.stringify(pw)})
db.session.add(u)
`;
const TARO = user('taro', 'taro@example.com', 'himitsu123');
const HANAKO = user('hanako', 'hanako@example.com', 'himitsu123');
const HANAKO_KANA = user('はなこ', 'hanako@example.com', 'himitsu123');
const imp = 'from app.models.user import User\n';

async function submit(page) {
  await Promise.all([page.waitForLoadState(), page.click('main button[type=submit], main input[type=submit]')]);
}

module.exports = [
  { out: D + 'day06/top-page.png', day: 6, size: [W, 330], run: async (p, h) => { await p.goto(h.url('/')); } },
  { out: D + 'day07/error-404.png', day: 7, size: [W, 380], run: async (p, h) => { await p.goto(h.url('/no-such-page')); } },
  { out: D + 'day09/top.png', day: 9, size: [W, 420], run: async (p, h) => { await p.goto(h.url('/')); } },
  { out: D + 'day10/top.png', day: 10, size: [W, 700], run: async (p, h) => { await p.goto(h.url('/')); } },
  { out: D + 'day11/top.png', day: 11, size: [W, 420], run: async (p, h) => { await p.goto(h.url('/')); } },

  { out: D + 'day12/login.png', day: 12, size: [W, 520], setup: imp + TARO, run: async (p, h) => { await p.goto(h.url('/login')); } },
  { out: D + 'day12/top-nav.png', day: 12, size: [W, 520], setup: imp + TARO, run: async (p, h) => { await p.goto(h.url('/')); } },
  { out: D + 'day12/login-error.png', day: 12, size: [W, 520], setup: imp + TARO,
    run: async (p, h) => { await h.login('taro@example.com', 'machigai'); } },
  { out: D + 'day12/login-success.png', day: 12, size: [W, 520], setup: imp + TARO,
    run: async (p, h) => { await h.login('taro@example.com', 'himitsu123'); } },

  { out: D + 'day13/s1-login-required.png', day: 13, size: [W, 520], setup: imp + TARO,
    run: async (p, h) => { await p.goto(h.url('/profile')); } },
  { out: D + 'day13/register-error.png', day: 13, size: [W, 520], setup: imp + TARO,
    run: async (p, h) => {
      await p.goto(h.url('/register'));
      await p.fill('input[name=name]', 'hanako');
      await p.fill('input[name=email]', 'hanako@example.com');
      await p.fill('input[name=password]', 'himitsu123');
      await p.fill('input[name=password_confirm]', 'himitsu124');
      await submit(p);
    } },
  { out: D + 'day13/register-done.png', day: 13, size: [W, 520], setup: imp + TARO,
    run: async (p, h) => {
      await p.goto(h.url('/register'));
      await p.fill('input[name=name]', 'hanako');
      await p.fill('input[name=email]', 'hanako@example.com');
      await p.fill('input[name=password]', 'himitsu123');
      await p.fill('input[name=password_confirm]', 'himitsu123');
      await submit(p);
    } },
  { out: D + 'day13/profile.png', day: 13, size: [W, 520], setup: imp + TARO + HANAKO,
    run: async (p, h) => { await h.login('hanako@example.com', 'himitsu123'); await p.goto(h.url('/profile')); } },
  { out: D + 'day13/edit-profile.png', day: 13, size: [W, 520], setup: imp + TARO + HANAKO,
    run: async (p, h) => { await h.login('hanako@example.com', 'himitsu123'); await p.goto(h.url('/profile/edit')); } },
  { out: D + 'day13/edit-profile-error.png', day: 13, size: [W, 520], setup: imp + TARO + HANAKO,
    run: async (p, h) => {
      await h.login('hanako@example.com', 'himitsu123');
      await p.goto(h.url('/profile/edit'));
      await p.fill('input[name=email]', 'taro@example.com');
      await submit(p);
    } },
  { out: D + 'day13/edit-profile-done.png', day: 13, size: [W, 520], setup: imp + TARO + HANAKO,
    run: async (p, h) => {
      await h.login('hanako@example.com', 'himitsu123');
      await p.goto(h.url('/profile/edit'));
      await p.fill('input[name=name]', 'はなこ');
      await p.fill('input[name=email]', 'Hanako@Example.com');
      await submit(p);
    } },
  { out: D + 'day13/password-wrong.png', day: 13, size: [W, 520], setup: imp + TARO + HANAKO_KANA,
    run: async (p, h) => {
      await h.login('hanako@example.com', 'himitsu123');
      await p.goto(h.url('/change_password'));
      await p.fill('input[name=current_password]', 'himitsu999');
      await p.fill('input[name=new_password]', 'aikotoba456');
      await p.fill('input[name=new_password_confirm]', 'aikotoba456');
      await submit(p);
    } },
  { out: D + 'day13/password-done.png', day: 13, size: [W, 520], setup: imp + TARO + HANAKO_KANA,
    run: async (p, h) => {
      await h.login('hanako@example.com', 'himitsu123');
      await p.goto(h.url('/change_password'));
      await p.fill('input[name=current_password]', 'himitsu123');
      await p.fill('input[name=new_password]', 'aikotoba456');
      await p.fill('input[name=new_password_confirm]', 'aikotoba456');
      await submit(p);
    } },
  { out: D + 'day13/logout.png', day: 13, size: [W, 520], setup: imp + TARO + HANAKO_KANA,
    run: async (p, h) => { await h.login('hanako@example.com', 'himitsu123'); await p.goto(h.url('/logout')); } },

  { out: D + 'day14/nav-member.png', day: 14, size: [W, 420], setup: imp + TARO,
    run: async (p, h) => { await h.login('taro@example.com', 'himitsu123'); } },
  { out: D + 'day14/nav-guest.png', day: 14, size: [W, 420], setup: imp + TARO,
    run: async (p, h) => {
      await h.login('taro@example.com', 'himitsu123');
      await Promise.all([p.waitForLoadState(), p.click('nav a:has-text("ログアウト")')]);
    } },
];
