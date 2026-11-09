// 目印つきコメントを「1つだけ」維持するための upsert。
// github-script からも node:test のモックからも呼べるよう、
// 依存（github クライアント）は引数で受け取る。

// 戻り値: 'created' | 'updated' | 'unchanged' | 'skipped'
// ok=true かつ既存コメントが無いときは、createWhenOk=false なら何もしない
// （不足があったときだけコメントを作る運用のため）。
export async function upsertMarkerComment({
  github,
  owner,
  repo,
  issueNumber,
  marker,
  body,
  ok,
  createWhenOk = false,
}) {
  const comments = await github.paginate(github.rest.issues.listComments, {
    owner,
    repo,
    issue_number: issueNumber,
    per_page: 100,
  });
  const existing = comments.find(
    (c) => c.user?.type === 'Bot' && c.body?.includes(marker),
  );
  if (existing) {
    if (existing.body === body) return 'unchanged';
    await github.rest.issues.updateComment({
      owner,
      repo,
      comment_id: existing.id,
      body,
    });
    return 'updated';
  }
  if (ok && !createWhenOk) return 'skipped';
  await github.rest.issues.createComment({
    owner,
    repo,
    issue_number: issueNumber,
    body,
  });
  return 'created';
}
