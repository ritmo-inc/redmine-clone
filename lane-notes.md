STATE RUNNING 2026-11-14T12:40Z | counts pending
mission: それぞれのプロジェクトに書いてあるプランに書いてある作業をやること / どのプロジェクトもまず既存のPRを本質的に対処することを作業を優先してください。そうしないと溜まってばっかりなので
model claude-opus-5-5 | advisor present | github via gh | push via git | png pending
goal: work plan redmine-clone as LEAD until DONE or DONE-WAITING | DONE-WAITING satisfies it: yes
repo rules: AGENTS.md, .github templates (PR/issue), [PBI]/[SBI] titles; no branch protection (private repo, free plan: API 403); merges so far by owner account with 0 reviews; methods squash/merge/rebase allowed -> squash (plan 459)
DEPLOY | merge to develop -> production (Render redeploy) | evidence render.yaml:14 branch: develop, :34 autoDeploy: true, :13 flask db upgrade; deploy-r2.yml on develop push writes releases/redmine-clone/dev/<sha>/ only
DEPLOY | merge to main -> production (tag, GitHub Release, R2 versioned ZIP) | evidence plan line 408, deploy-r2.yml
---
START 2026-11-14T12:40Z lead session (Mac lane). handoff: restart packet 2026-11-14 20:40 JST; next step = PR 171 review
DECIDED | develop merges allowed although DEPLOY says production | reason owner answer 4-b 「はい（全部）」 (plan answers line 21, ruling line 27) and the plan's rule: only PRs not touching app/, migrations/, render.yaml, pyproject.toml, poetry.lock (plan line 460); owner's words win over G5 | revert: revert PR on develop
DECIDED | paid auto review condition (plan 397 (b)) not blocking | reason workflow "Claude Code Review" is disabled_manually, so ready does not trigger it; re-check after each ready | revert: ask owner if it is re-enabled
worktree /Users/kouiso/ghq/_lanes/rc-notes notes/redmine-clone (this file) | NOTES PR #176 (never merged)
manager spawned 12:50Z name rc-manager (fable high), scene a pending
members 12:50Z: m171 (PR 171 prep), m172 (PR 172 prep, 12 vs 22), m174 (PR 174 local pytest), msweep (2.4 unpushed sweep)

worktree /Users/kouiso/ghq/_lanes/rc-lead develop clean (.omc/ tool output only)
worktree rc-w171 docs/refresh-roadmap-20261111 clean | rc-w172 fix/s19-minutes clean | rc-w172-dev detached develop clean | rc-wci ci/run-on-develop-prs clean
worktree /Users/kouiso/ghq/ritmo-inc/redmine-clone chore/remove-custom-words | left: cdce00c (content merged as #152), branch ccr-2d4474a7-dcepn3 (upstream gone, ~12 commits, not checked), wip/session-sweep-20260706 c6b9dda (local backup of hook/devcontainer edits; not pushed: owner's own work, references a hook file not in the commit)
DECIDED | wip/session-sweep-20260706 stays local, not pushed | reason owner's 07-06 backup of personal tooling, not this plan's work | revert: push it as wip/ branch
FINDING 12:55Z | a Figma personal access token sits in .devcontainer/setup-mcp.sh on origin/develop (since commit e090762, 2025-11). Not in the learner ZIP (scaffold-manifest.json:295 excludes .devcontainer/**). Validity not checked. Value not copied anywhere.

## needs owner
- Figma token in the repo (.devcontainer/setup-mcp.sh): revoke it in Figma (needs his login). Recommendation: revoke; the lane can then open a PR that reads it from an env var instead.
- O5: new GitHub and Render accounts for the Day18/Day24 checks (who creates them, when; otherwise S17 stays BLOCKED)
- O7: only if needed by plan line 408 (1); decided by facts after S19

## for main session
- develop merges redeploy Render production (render.yaml). Lane proceeds on owner answer 4-b; G5 would otherwise send them to the owner. Named here so 統括 can overrule.
- free disk on / is 19 GiB (< 20 GiB floor): no heavy build on this Mac until space returns
