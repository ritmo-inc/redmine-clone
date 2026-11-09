import assert from 'node:assert/strict';
import test from 'node:test';
import { upsertMarkerComment } from './upsert-comment.mjs';

function mockGithub(comments) {
  const calls = { create: [], update: [] };
  return {
    calls,
    paginate: async () => comments,
    rest: {
      issues: {
        listComments: {},
        createComment: async (args) => {
          calls.create.push(args);
          return { data: { id: 999 } };
        },
        updateComment: async (args) => {
          calls.update.push(args);
          return {};
        },
      },
    },
  };
}

const base = { owner: 'o', repo: 'r', issueNumber: 1, marker: '<!-- m -->' };

test('upsert: 既存の目印コメントがあれば更新する', async () => {
  const github = mockGithub([
    { id: 1, user: { type: 'Bot' }, body: '<!-- m -->\n古い文面' },
  ]);
  const result = await upsertMarkerComment({ ...base, github, body: '<!-- m -->\n新しい', ok: false });
  assert.equal(result, 'updated');
  assert.equal(github.calls.update[0].comment_id, 1);
  assert.equal(github.calls.create.length, 0);
});

test('upsert: 無ければ新規作成する', async () => {
  const github = mockGithub([]);
  const result = await upsertMarkerComment({ ...base, github, body: '<!-- m -->\n新しい', ok: false });
  assert.equal(result, 'created');
  assert.equal(github.calls.create.length, 1);
});

test('upsert: 同じ文面なら触らない', async () => {
  const body = '<!-- m -->\n同じ';
  const github = mockGithub([{ id: 1, user: { type: 'Bot' }, body }]);
  const result = await upsertMarkerComment({ ...base, github, body, ok: false });
  assert.equal(result, 'unchanged');
  assert.equal(github.calls.update.length, 0);
});

test('upsert: 合格時は既存があればOKに更新、無ければ作らない', async () => {
  const none = mockGithub([]);
  const skipped = await upsertMarkerComment({ ...base, github: none, body: '<!-- m -->\n✅', ok: true });
  assert.equal(skipped, 'skipped');
  assert.equal(none.calls.create.length, 0);

  const withOld = mockGithub([
    { id: 2, user: { type: 'Bot' }, body: '<!-- m -->\n❌ 以前の指摘' },
  ]);
  const updated = await upsertMarkerComment({ ...base, github: withOld, body: '<!-- m -->\n✅', ok: true });
  assert.equal(updated, 'updated');
});

test('upsert: 人間のコメントは目印があっても触らない', async () => {
  const github = mockGithub([
    { id: 1, user: { type: 'User' }, body: '<!-- m -->\n人が書いた' },
  ]);
  const result = await upsertMarkerComment({ ...base, github, body: '<!-- m -->\n新しい', ok: false });
  assert.equal(result, 'created');
  assert.equal(github.calls.update.length, 0);
});
