#!/usr/bin/env sh
set -e

cd /repo

# Init repo local si no existe
if [ ! -d ".git" ]; then
  git init
  git config user.name "${GIT_USER_NAME}"
  git config user.email "${GIT_USER_EMAIL}"
  git checkout -b "${GIT_BRANCH}"
  git remote add origin "${GIT_REMOTE}"
fi

# Loop: commit & push periódico de workflows/
while true; do
  git add workflows
  # Sólo commitea si hay cambios
  if ! git diff --cached --quiet; then
    MSG="auto: sync workflows $(date -u +'%Y-%m-%dT%H:%M:%SZ')"
    git commit -m "$MSG"
    # Crea la rama remota si no existe
    git push -u origin "${GIT_BRANCH}" || true
  fi
  sleep "${GIT_PUSH_INTERVAL:-60}"
done
