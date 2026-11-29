#!/bin/bash
set -euo pipefail
umask 077

root="$(cd "$(dirname "$0")/../.." && pwd)"
output="${TELEKLAUS_BUILD_DIR:-$(mktemp -d "${TMPDIR:-/tmp}/teleklaus-build.XXXXXX")}"
mkdir -p "$output"
output="$(cd "$output" && pwd)"
archive="$output/TeleKlaus.xcarchive"
ipa="$output/export/ClaudeRemote.ipa"
team=J3T7B3V6YJ
bundle=com.paulmakesstuff.teleklaus
profile="${TELEKLAUS_PROFILE_PATH:-}"
activity_profile="${TELEKLAUS_CALL_ACTIVITY_PROFILE_PATH:-}"

archive_app() {
    xcodebuild archive -project "$root/ios/ClaudeRemote.xcodeproj" -scheme ClaudeRemote \
        -configuration Debug -destination 'generic/platform=iOS' \
        -derivedDataPath "$output/DerivedData" -archivePath "$archive" "$@" -quiet
}

if [[ -n "$profile" ]]; then
    # Xcode 15 cannot select some installed profiles at archive time.
    if [[ -z "$activity_profile" ]]; then
        printf '%s\n' 'Set TELEKLAUS_CALL_ACTIVITY_PROFILE_PATH to a development profile for the CallActivity extension.' >&2
        exit 1
    fi
    security cms -D -i "$profile" > "$output/profile.plist"
    security cms -D -i "$activity_profile" > "$output/activity-profile.plist"
    security find-identity -v -p codesigning > "$output/identities.txt"
    identity="$(python3 - "$output" "$team" "$bundle" <<'PY'
from datetime import datetime, timezone
from hashlib import sha1
from pathlib import Path
import plistlib
import re
import sys

output, team, bundle = sys.argv[1:]
directory = Path(output)


def prepare(profile_file, output_file, app_id, needs_apns):
    profile = plistlib.loads((directory / profile_file).read_bytes())
    entitlements = profile["Entitlements"]
    allowed_id = entitlements.get("application-identifier", "")
    matches = allowed_id == app_id or (
        not needs_apns and allowed_id.endswith(".*") and app_id.startswith(allowed_id[:-1])
    )
    expires = profile["ExpirationDate"].replace(tzinfo=timezone.utc)
    devices = set(profile.get("ProvisionedDevices", []))
    if not (expires > datetime.now(timezone.utc) and devices and matches
            and entitlements.get("com.apple.developer.team-identifier") == team
            and entitlements.get("get-task-allow") is True
            and (not needs_apns or entitlements.get("aps-environment") == "development")):
        sys.exit(f"An unexpired development profile with registered devices is required for {app_id}.")
    signed = {"application-identifier": app_id, "com.apple.developer.team-identifier": team, "get-task-allow": True}
    if needs_apns:
        signed["aps-environment"] = "development"
    (directory / output_file).write_bytes(plistlib.dumps(signed))
    fingerprints = [sha1(certificate).hexdigest().upper() for certificate in profile["DeveloperCertificates"]]
    return fingerprints, devices


app_id = f"{team}.{bundle}"
app_certs, app_devices = prepare("profile.plist", "Entitlements.plist", app_id, True)
activity_certs, activity_devices = prepare(
    "activity-profile.plist", "ActivityEntitlements.plist", app_id + ".callactivity", False
)
if not app_devices.intersection(activity_devices):
    sys.exit("The app and CallActivity development profiles have no registered device in common.")
identities = set(re.findall(r'^\s*\d+\) ([A-F0-9]{40}) "[^"]+"[ \t]*$',
                            (directory / "identities.txt").read_text(), re.MULTILINE))
identity = next((fingerprint for fingerprint in app_certs if fingerprint in identities and fingerprint in activity_certs), None)
if identity is None:
    sys.exit("No local code-signing identity matches both TeleKlaus profiles.")
print(identity)
PY
)"
    archive_app CODE_SIGNING_ALLOWED=NO
    app="$archive/Products/Applications/ClaudeRemote.app"
    activity="$app/PlugIns/CallActivity.appex"
    cp "$activity_profile" "$activity/embedded.mobileprovision"
    codesign --force --sign "$identity" --entitlements "$output/ActivityEntitlements.plist" \
        --generate-entitlement-der "$activity"
    cp "$profile" "$app/embedded.mobileprovision"
    codesign --force --sign "$identity" --entitlements "$output/Entitlements.plist" \
        --generate-entitlement-der "$app"
    codesign --verify --deep --strict "$app"
    mkdir -p "$output/export"
    staging="$(mktemp -d "$output/ipa.XXXXXX")"
    trap 'rm -rf "$staging"' EXIT
    mkdir "$staging/Payload"
    ditto "$app" "$staging/Payload/ClaudeRemote.app"
    ditto -c -k --norsrc --noextattr --noqtn --keepParent "$staging/Payload" "$ipa"
else
    archive_app
    method=development
    if [[ "$(xcodebuild -version | awk 'NR == 1 { split($2, v, "."); print v[1] }')" -ge 16 ]]; then
        method=debugging
    fi
    python3 - "$output/ExportOptions.plist" "$method" "$team" <<'PY'
import plistlib
import sys

path, method, team = sys.argv[1:]
with open(path, "wb") as stream:
    plistlib.dump({"method": method, "teamID": team}, stream)
PY
    xcodebuild -exportArchive -archivePath "$archive" -exportPath "$output/export" \
        -exportOptionsPlist "$output/ExportOptions.plist" -quiet
fi

printf 'Archive: %s\nIPA: %s\n' "$archive" "$ipa"
