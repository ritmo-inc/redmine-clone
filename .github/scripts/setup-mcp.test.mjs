import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { chmodSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

const repoRoot = resolve(fileURLToPath(new URL('../..', import.meta.url)));
const setupScript = join(repoRoot, '.devcontainer', 'setup-mcp.sh');

function makeFakeClaude(initialState = '') {
  const dir = mkdtempSync(join(tmpdir(), 'setup-mcp-test-'));
  const bin = join(dir, 'bin');
  const home = join(dir, 'home');
  mkdirSync(bin, { recursive: true });
  mkdirSync(home, { recursive: true });
  writeFileSync(join(home, 'state'), initialState);
  const fake = `#!/bin/bash
set -e
state="${'${'}FAKE_CLAUDE_HOME}/state"
adds="${'${'}FAKE_CLAUDE_HOME}/adds"
count="${'${'}FAKE_CLAUDE_HOME}/list-count"
if [ "$1" = "mcp" ] && [ "$2" = "list" ]; then
  echo list >> "$count"
  cat "$state" 2>/dev/null || true
  exit 0
fi
if [ "$1" = "mcp" ] && [ "$2" = "add" ]; then
  printf '%s\\n' "$*" >> "$adds"
  printf '%s: added\\n' "$3" >> "$state"
  exit 0
fi
echo unexpected claude invocation: "$*" >&2
exit 2
`;
  const executable = join(bin, 'claude');
  writeFileSync(executable, fake);
  chmodSync(executable, 0o755);
  return {
    dir,
    home,
    env: {
      ...process.env,
      PATH: `${bin}:${process.env.PATH}`,
      FAKE_CLAUDE_HOME: home,
    },
  };
}

function runSetup(env) {
  return execFileSync('bash', [setupScript], {
    cwd: repoRoot,
    env,
    encoding: 'utf8',
  });
}

function readIfExists(path) {
  try {
    return readFileSync(path, 'utf8');
  } catch {
    return '';
  }
}

function lineCount(text) {
  return text.trim().length === 0 ? 0 : text.trim().split('\n').length;
}

test('空と空白だけの Tavily/Figma は飛ばし、一覧は1回だけ読む', () => {
  const fake = makeFakeClaude();
  const env = {
    ...fake.env,
    TAVILY_API_KEY: ' \t ',
    FIGMA_TOKEN: '',
  };
  const output = runSetup(env);
  const adds = readIfExists(join(fake.home, 'adds'));
  const count = lineCount(readIfExists(join(fake.home, 'list-count')));

  assert.match(output, /TAVILY_API_KEY が空のため/);
  assert.match(output, /FIGMA_TOKEN が空のため/);
  assert.match(adds, /mcp add github-remote /);
  assert.doesNotMatch(adds, /mcp add tavily /);
  assert.doesNotMatch(adds, /mcp add figma /);
  assert.equal(count, 1);
  rmSync(fake.dir, { recursive: true, force: true });
});

test('鍵は参照のまま登録し、ダミー値そのものはコマンドへ出ない', () => {
  const fake = makeFakeClaude();
  const env = {
    ...fake.env,
    TAVILY_API_KEY: 'dummy-tavily-value',
    FIGMA_TOKEN: 'dummy-figma-value',
  };
  runSetup(env);
  const adds = readIfExists(join(fake.home, 'adds'));

  assert.match(adds, /mcp add tavily --scope user --env TAVILY_API_KEY=\$\{TAVILY_API_KEY\} /);
  assert.match(adds, /mcp add figma --scope user --env FIGMA_TOKEN=\$\{FIGMA_TOKEN\} /);
  assert.doesNotMatch(adds, /dummy-tavily-value/);
  assert.doesNotMatch(adds, /dummy-figma-value/);
  rmSync(fake.dir, { recursive: true, force: true });
});

test('登録済み表示の揺れを検出し、github を github-remote と混同しない', () => {
  const fake = makeFakeClaude('* github-remote - connected\n  • tavily: connected\nfigma - connected\n');
  const env = {
    ...fake.env,
    TAVILY_API_KEY: 'dummy-tavily-value',
    FIGMA_TOKEN: 'dummy-figma-value',
  };
  const output = runSetup(env);
  const adds = readIfExists(join(fake.home, 'adds'));

  assert.match(output, /github-remote は登録済み/);
  assert.match(output, /tavily は登録済み/);
  assert.match(output, /figma は登録済み/);
  assert.doesNotMatch(adds, /mcp add github-remote /);
  assert.doesNotMatch(adds, /mcp add tavily /);
  assert.doesNotMatch(adds, /mcp add figma /);
  assert.match(adds, /mcp add github --scope user /);
  rmSync(fake.dir, { recursive: true, force: true });
});

test('2回目の実行では登録済みを増やさない', () => {
  const fake = makeFakeClaude();
  const env = {
    ...fake.env,
    TAVILY_API_KEY: 'dummy-tavily-value',
    FIGMA_TOKEN: 'dummy-figma-value',
  };
  runSetup(env);
  const first = readIfExists(join(fake.home, 'adds'));
  runSetup(env);
  const second = readIfExists(join(fake.home, 'adds'));

  assert.equal(second, first);
  rmSync(fake.dir, { recursive: true, force: true });
});
