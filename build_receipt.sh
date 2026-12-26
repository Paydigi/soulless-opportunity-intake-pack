#!/usr/bin/env bash
# Unexecuted here: first verify installed exact official publisher packages.
set -euo pipefail
umask 077
cd -- "$(dirname -- "$0")"
ROOT="$PWD"
BIN="$ROOT/node_modules/.bin"
for tool in knolo-box knolo knolo-mcp; do test -x "$BIN/$tool" || { echo "Missing reviewed $tool executable" >&2; exit 1; }; done
run=$(mktemp -d "$ROOT/receipt-run.XXXXXXXX")
pub="$run/publisher"
recv="$run/receiver"
mkdir -p "$pub/skills" "$pub/managed-skills" "$recv/image" "$recv/audit"
cp -R "$ROOT/publisher/skills/opportunity-intake-pack" "$pub/skills/"
# Limit environment to a local synthetic home. Never set --allow-private.
env -i PATH="$PATH" HOME="$pub" "$BIN/knolo-box" init --config "$pub/box.config.json" --skills "$pub/skills" --managed-skills "$pub/managed-skills" --agent publisher
env -i PATH="$PATH" HOME="$pub" "$BIN/knolo-box" build --config "$pub/box.config.json"
src="$pub/.knolo/box"
cp "$src/skills.v5" "$src/policy.json" "$src/pins.json" "$recv/image/"
pin=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["scopes"]["skills"]["sha256"])' "$recv/image/pins.json")
env -i PATH="$PATH" HOME="$recv" "$BIN/knolo" verify "$recv/image/skills.v5"
env -i PATH="$PATH" HOME="$recv" "$BIN/knolo" mount add "sha256:$pin" --path "$recv/image/skills.v5" --policy "$recv/image/policy.json" --config "$recv/knolo-mcp.json" --id skills --agent receiver --audit-dir "$recv/audit"
rid=$(env -i PATH="$PATH" HOME="$recv" python3 "$ROOT/receipt_query.py" "$BIN/knolo-mcp" "$recv/knolo-mcp.json" "$recv/audit")
env -i PATH="$PATH" HOME="$recv" "$BIN/knolo" receipt export "$rid" --config "$recv/knolo-mcp.json" --out "$recv/result.receipt.json" --redact
env -i PATH="$PATH" HOME="$recv" "$BIN/knolo" receipt verify "$recv/result.receipt.json" --pack "$recv/image/skills.v5" > "$recv/verify.json"
env -i PATH="$PATH" HOME="$recv" "$BIN/knolo" receipt cite "$recv/result.receipt.json" --pack "$recv/image/skills.v5" > "$recv/cite.json"
python3 -c 'import json,sys; assert json.load(open(sys.argv[1]))["ok"] is True' "$recv/verify.json"
printf '%s\n' "$run"
