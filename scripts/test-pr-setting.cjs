const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');

const workflow = fs.readFileSync(
  path.join(__dirname, '../.github/workflows/pr-setting.yml'), 'utf8'
);
const match = workflow.match(/^          script: \|\n((?: {12}.*\n|[ \t]*\n)+)/m);
assert.ok(match, 'Author assignment script must exist');
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor;
const assignAuthor = new AsyncFunction('github', 'context', 'core', match[1]);

function fixture(checkError, assignError) {
  const checks = [];
  const assignments = [];
  const notices = [];
  return {
    checks, assignments, notices,
    github: { rest: { issues: {
      async checkUserCanBeAssigned(params) {
        checks.push(params);
        if (checkError) throw checkError;
        return { status: 204 };
      },
      async addAssignees(params) {
        assignments.push(params);
        if (assignError) throw assignError;
      }
    } } },
    core: { notice(message) { notices.push(message); } }
  };
}

const context = {
  repo: { owner: 'owner', repo: 'repo' },
  issue: { number: 7 },
  payload: { pull_request: { user: { login: 'author' } } }
};

test('assignable author receives the existing assignment request', async () => {
  const f = fixture();
  await assignAuthor(f.github, context, f.core);
  assert.deepEqual(f.checks, [{ owner: 'owner', repo: 'repo', assignee: 'author' }]);
  assert.deepEqual(f.assignments, [{
    owner: 'owner', repo: 'repo', issue_number: 7, assignees: ['author']
  }]);
  assert.deepEqual(f.notices, []);
});

test('unassignable author is reported without changing assignees', async () => {
  const f = fixture({ status: 404 });
  await assignAuthor(f.github, context, f.core);
  assert.deepEqual(f.assignments, []);
  assert.equal(f.notices.length, 1);
  assert.match(f.notices[0], /author.*not assignable/);
});

test('eligibility authentication, permission and server failures remain failures', async () => {
  for (const status of [401, 403, 500]) {
    const error = Object.assign(new Error('API failure'), { status });
    const f = fixture(error);
    await assert.rejects(assignAuthor(f.github, context, f.core), e => e === error);
    assert.deepEqual(f.assignments, []);
    assert.deepEqual(f.notices, []);
  }
});

test('assignment failure is not suppressed after eligibility succeeds', async () => {
  const error = Object.assign(new Error('Forbidden'), { status: 403 });
  const f = fixture(undefined, error);
  await assert.rejects(assignAuthor(f.github, context, f.core), e => e === error);
  assert.equal(f.assignments.length, 1);
  assert.deepEqual(f.notices, []);
});
