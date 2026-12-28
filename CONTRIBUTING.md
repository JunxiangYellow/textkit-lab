# 协作约定（GitHub Flow · 双会话并行版）

本项目由两个会话在同一台电脑上模拟两名开发者并行开发，一切协同都通过 GitHub 远端完成。

## 角色

| 会话 | git 身份 | 本地 clone | 任务 |
| --- | --- | --- | --- |
| 会话 A | `dev-a` | `E:\WorkSpace\textkit-lab-a` | #1、#3、发布 |
| 会话 B | `dev-b` | `E:\WorkSpace\textkit-lab-b` | #2、#4 |

## 分支

- `main` 受保护：禁止直接推送，所有变更经 PR 合入。
- 分支命名：`feature/<issue号>-<slug>`、`test/<issue号>-<slug>`、`docs/<issue号>-<slug>`、`chore/<issue号>-<slug>`、`hotfix/<issue号>-<slug>`。
- 每个 Issue 一条短分支，从最新 `origin/main` 切出；合并后删除。

## 提交

- 使用 Conventional Commits：`type(scope): summary`，类型包括 `feat`、`fix`、`docs`、`test`、`refactor`、`chore`、`ci`。
- 一个提交只做一件事，不提交无关文件。

## PR

- 标题同样遵循 Conventional Commits；正文按模板填写，完成型 PR 写 `Closes #N`，发布型 PR 写 `Refs #N`。
- 合并前必须：CI 的 `test` 检查通过，且分支已基于最新 `main`（strict）。
- 合并方式：Merge commit，`gh pr merge --merge --delete-branch`。

## 评审（双会话模拟）

- 交叉评审：会话 A 的 PR 由会话 B 评审，会话 B 的 PR 由会话 A 评审。
- 评审评论前缀：`【评审·会话B】` / `【评审·会话A】`；作者回复前缀：`【会话A】` / `【会话B】`。
- 至少一轮：`请求修改：…` → 作者修改并回复 `已修改：…` → 评审方回复 `通过`。
- 同一 GitHub 账号无法正式 Approve，因此评审结论以评论为准。

## 同步

- 开工前、推送前先 `git fetch origin`。
- PR 显示 `BEHIND` 时：`git rebase origin/main` → 解决冲突 → `git push --force-with-lease` → 等 CI 重跑。
- 禁止对 `main` 强推；只允许对自己的个人分支使用 `--force-with-lease`。
- 只能修改自己 Issue 的「范围」里列出的文件。