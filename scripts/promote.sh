#!/usr/bin/env bash
# Befördert einen Branch per Fast-Forward: dev -> staging oder staging -> prod.
# (Aus EasyTrip übernommen, T53; in TeleKlaus unverändert gültig.)
# Standard ist Trockenlauf; gepusht wird nur mit --push. Es entsteht nie ein
# Merge-Commit: der veröffentlichte SHA ist exakt der getestete SHA.
#
#   scripts/promote.sh dev staging            # Trockenlauf
#   scripts/promote.sh staging prod           # Trockenlauf inkl. Grün-Prüfung
#   scripts/promote.sh staging prod --push    # wirklich pushen (startet Xcode Cloud)
#
# Kann das Skript die Check-Runs (z. B. Xcode Cloud) nicht lesen (Token ohne
# Berechtigung: HTTP 403), gilt der Xcode-Cloud-Lauf als UNGEPRÜFT. Dann braucht
# staging -> prod zusätzlich --xcode-cloud-gruen: ein Mensch hat den grünen
# Xcode-Cloud-Lauf auf genau diesem SHA gesehen.
#
# Voraussetzungen: git, gh (angemeldet). Keine Schreibrechte außer dem Push.
set -euo pipefail

usage() { echo "Aufruf: $0 <dev staging | staging prod> [--push] [--xcode-cloud-gruen]" >&2; exit 2; }
[ $# -ge 2 ] || usage
FROM=$1; TO=$2; shift 2
PUSH=""; XC_OK=""
for a in "$@"; do
  case "$a" in
    --push) PUSH=--push ;;
    --xcode-cloud-gruen) XC_OK=1 ;;
    *) usage ;;
  esac
done
case "$FROM>$TO" in
  dev\>staging|staging\>prod) ;;
  *) echo "Nicht erlaubt: $FROM -> $TO (nur dev->staging, staging->prod)." >&2; exit 2 ;;
esac

git fetch -q origin "$FROM" "$TO"
SRC=$(git rev-parse "origin/$FROM")
DST=$(git rev-parse "origin/$TO")

echo "Quelle  origin/$FROM  ${SRC:0:7}"
echo "Ziel    origin/$TO  ${DST:0:7}"

if [ "$SRC" = "$DST" ]; then echo "Nichts zu tun: $TO steht schon auf $FROM."; exit 0; fi
if ! git merge-base --is-ancestor "$DST" "$SRC"; then
  echo "ABBRUCH: $TO ist kein Vorfahre von $FROM, ein Fast-Forward ist nicht möglich." >&2
  echo "         (Nicht mergen oder forcen; erst klären, warum $TO abweicht.)" >&2
  exit 1
fi
echo "Fast-Forward möglich: $(git rev-list --count "$DST..$SRC") Commit(s)."

if [ "$TO" = "prod" ]; then
  # Freigabe nur für genau diesen SHA, nur wenn die Tests dort grün waren.
  RUN=$(gh run list --workflow tests.yml --branch "$FROM" --commit "$SRC" \
        --json conclusion,status,url --limit 1 \
        --jq '.[0] | "\(.status) \(.conclusion) \(.url)"' 2>/dev/null || true)
  if [ -z "$RUN" ] || [ "$RUN" = "null null null" ]; then
    echo "ABBRUCH: Kein Tests-Lauf auf ${SRC:0:7} ($FROM) gefunden." >&2; exit 1
  fi
  echo "Tests-Lauf auf ${SRC:0:7}: $RUN"
  case "$RUN" in
    "completed success "*) ;;
    *) echo "ABBRUCH: Der Lauf auf diesem SHA ist nicht grün." >&2; exit 1 ;;
  esac
  # Weitere Checks am Commit (Xcode Cloud meldet sich als Check-Run): kein roter erlaubt.
  if CHK=$(gh api "repos/{owner}/{repo}/commits/$SRC/check-runs" \
        --jq '[.check_runs[] | select(.conclusion=="failure" or .conclusion=="cancelled" or .conclusion=="timed_out")] | length' 2>/dev/null); then
    if [ "$CHK" != "0" ]; then
      echo "ABBRUCH: $CHK Check(s) am Commit sind nicht grün." >&2; exit 1
    fi
    echo "Check-Runs gelesen: keine roten."
  else
    echo "WARNUNG: Check-Runs nicht lesbar (Token ohne Berechtigung). Xcode Cloud ist UNGEPRÜFT." >&2
    if [ -z "$XC_OK" ]; then
      echo "ABBRUCH: Grünen Xcode-Cloud-Lauf auf ${SRC:0:7} selbst prüfen und mit --xcode-cloud-gruen bestätigen." >&2
      exit 1
    fi
    echo "Xcode Cloud: von Hand als grün bestätigt (--xcode-cloud-gruen)."
  fi
fi

if [ "$PUSH" != "--push" ]; then
  echo "Trockenlauf: kein Push. Mit --push würde $TO auf ${SRC:0:7} gesetzt."
  [ "$TO" = "staging" ] && echo "Hinweis: Push auf staging startet tests.yml (Backend-Tests auf Linux, danach macOS = grob 100-150 Kontingent-Minuten)."
  [ "$TO" = "prod" ] && echo "Hinweis: Push auf prod startet Xcode Cloud (Archive + TestFlight)."
  exit 0
fi

# Normaler Push (kein --force): Git lehnt alles ab, was kein Fast-Forward ist.
git push origin "$SRC:refs/heads/$TO"
echo "OK: $TO steht jetzt auf ${SRC:0:7}."
