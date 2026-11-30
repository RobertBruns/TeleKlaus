#!/bin/sh
# Cron entry and symlink are managed on the agent host.
set -eu

job_command="${TK_JOB_COMMAND:-$HOME/bin/tk-job}"
repositories="${TK_REPOSITORIES:-$HOME/repositories}"
prompt='Prüfe die Commits der letzten 24 Stunden (git log, git diff). Liste Probleme (Fehler, fehlende Tests, offene TODOs). Gibt es welche, frag mich in einer Frage, welche du beheben sollst, und behebe nur diese, ohne Commit. Sonst melde ohne Frage fertig.'

count=0
failed=0
for project in "$repositories"/*; do
    [ -e "$project/.git" ] && [ ! -L "$project" ] || continue
    name=${project##*/}
    case "$name" in
        *[!a-zA-Z0-9._-]*) continue ;;
    esac
    if ! latest=$(git -C "$project" log --all --since=24.hours -1 --format=%H); then
        failed=1
        continue
    fi
    [ -n "$latest" ] || continue
    if ! "$job_command" new "$name" "$prompt" --profil bearbeiten --source cron; then
        failed=1
        continue
    fi
    count=$((count + 1))
    [ "$count" -lt 5 ] || break
done
exit "$failed"
