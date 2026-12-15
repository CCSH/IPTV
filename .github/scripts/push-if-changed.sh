#!/usr/bin/env bash
# 并发安全的提交推送：每次推送前把本地对齐到远端最新提交，冲突则重试。
# 用法: push-if-changed.sh "<提交信息>" <路径> [路径...]
set -euo pipefail

msg="${1:?用法: push-if-changed.sh <提交信息> <路径...>}"
shift
[ "$#" -gt 0 ] || { echo "❌ 至少需要一个路径"; exit 2; }

branch="${GITHUB_REF_NAME:-main}"

# 文件参数不存在时不参与暂存，避免生成失败导致产物被误删
existing=()
for p in "$@"; do
  if [ -d "$p" ]; then
    existing+=("$p")
  elif [ -f "$p" ]; then
    existing+=("$p")
  else
    echo "⚠️ 路径不存在，跳过: $p"
  fi
done
[ "${#existing[@]}" -gt 0 ] || { echo "❌ 没有可提交的路径"; exit 0; }

git config user.name "github-actions[bot]"
git config user.email "github-actions[bot]@users.noreply.github.com"

for attempt in 1 2 3 4 5; do
  git fetch --quiet --depth=1 origin "$branch"
  # 以远端最新提交为基线，工作区里生成的产物保持不变
  git reset --quiet --mixed FETCH_HEAD
  git add -A -- "${existing[@]}"
  if git diff --cached --quiet; then
    echo "ℹ️ 无文件变更，跳过提交推送"
    exit 0
  fi
  git commit --quiet -m "$msg"
  if git push --quiet origin "HEAD:$branch"; then
    echo "✅ 推送成功"
    exit 0
  fi
  echo "⚠️ 第 ${attempt} 次推送冲突，重新对齐远端后重试"
  sleep $((attempt * 2))
done

echo "❌ 重试多次仍无法推送"
exit 1
