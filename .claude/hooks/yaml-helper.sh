#!/usr/bin/env bash
# Shared Bash API for the strict Python configuration implementation.
# Public functions remain stable for existing hooks and skill bootstrap grants.
# Parsing, schema, defaults, local scope and rigor live only in tools/games/config.py.

_YH_TOOL_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." 2>/dev/null && pwd)"
_yaml_helper_python=""

_yaml_helper_set_root() {
  if [ -f project.yaml ] || [ -f project.local.yaml ] || [ -d .claude ]; then
    _YH_ROOT="$PWD"
  elif [ -n "${CLAUDE_PROJECT_DIR:-}" ] && { [ -f "$CLAUDE_PROJECT_DIR/project.yaml" ] || [ -d "$CLAUDE_PROJECT_DIR/.claude" ]; }; then
    _YH_ROOT="$CLAUDE_PROJECT_DIR"
  else
    _YH_ROOT="$_YH_TOOL_ROOT"
  fi
}

_yaml_helper_resolve_python() {
  [ -n "$_yaml_helper_python" ] && return 0
  local candidate
  for candidate in "${GAMES_PYTHON:-}" "$_YH_TOOL_ROOT/.venv/bin/python" \
                   "$_YH_TOOL_ROOT/.venv/Scripts/python.exe" python3 python py; do
    [ -n "$candidate" ] || continue
    if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys, yaml; assert sys.version_info >= (3, 10)' >/dev/null 2>&1; then
      _yaml_helper_python="$candidate"
      return 0
    fi
  done
  echo "GAMES config: Python 3.10+ and PyYAML are required; run make install." >&2
  return 1
}

_yh_call() {
  _yaml_helper_set_root
  _yaml_helper_resolve_python || return 2
  # No empty-array expansion: bash 3.2 treats "${a[@]}" of () as unbound under set -u.
  if [ "${GAMES_CONFIG_CI:-0}" = 1 ]; then set -- --ci "$@"; fi
  "$_yaml_helper_python" "$_YH_TOOL_ROOT/tools/games/config.py" --root "$_YH_ROOT" "$@"
}

get_yaml_key() { _yh_call get "$@"; }
get_yaml_array() { _yh_call array "$@"; }
get_yaml_child_keys() { _yh_call children "$@"; }
get_effective_yaml_key() { _yh_call effective "$@"; }
get_effective_yaml_array() { _yh_call effective-array "$@"; }
get_yaml_default() { _yh_call default "$@"; }
validate_yaml_enum() { _yh_call validate "$@"; }
validate_enum_value() { _yh_call validate-value "$@"; }
is_locally_overridable() { _yh_call local-key "$@"; }
resolve_setting() { _yh_call resolve "$@"; }
inspect_config() { _yh_call inspect; }
resolve_code_root() { _yh_call code-root; }
resolve_command() { _yh_call command "$@"; }

config_python() {
  # Call without command substitution to cache the runtime in the caller shell.
  _yaml_helper_resolve_python || return 2
  printf '%s\n' "$_yaml_helper_python"
}

validate_local_yaml_base() {
  _yaml_helper_set_root
  if [ -f "$_YH_ROOT/project.local.yaml" ] && [ ! -f "$_YH_ROOT/project.yaml" ]; then
    echo "project.local.yaml requires project.yaml; run /start to configure the project." >&2
    return 1
  fi
  return 0
}

validate_local_scope() {
  _yaml_helper_set_root
  local file="${1:-$_YH_ROOT/project.local.yaml}"
  [ -f "$file" ] || return 0
  _yh_call validate-local "$file"
}

session_state_enabled() {
  local value
  value=$(get_effective_yaml_key features.session_state) || return 0
  [ "$value" != off ]
}

is_always_ask_category() {
  # Invalid configuration cannot reduce an approval requirement.
  _yh_call always-ask "$1"
  local result=$?
  [ "$result" != 1 ]
}

resolve_config() {
  # Claude Code must still render the skill to explain an invalid config.
  # The error block explicitly stops config-dependent writes/builds.
  _yh_call block "$@" || printf '%s\n' \
    'CONFIG ERROR: configuration runtime unavailable. Run make install; stop configuration-dependent writes and builds.'
  return 0
}

log_decision() {
  _yaml_helper_set_root
  local skill="$1"
  local point="$2"
  local options="$3"
  local chosen="$4"
  local reason="$5"
  local category="$6"
  local logfile="$_YH_ROOT/production/session-logs/decision-log.md"
  mkdir -p "$(dirname "$logfile")"
  if [ ! -f "$logfile" ]; then
    printf '# Decision Log\n\nAppend-only audit trail of decisions made in autonomous mode.\n' > "$logfile"
  fi
  local timestamp
  timestamp=$(date -u +"%Y-%m-%dT%H:%M:%SZ" 2>/dev/null || date -u)
  cat >> "$logfile" <<EOF

## $timestamp — $skill

**Decision point:** $point
**Options considered:** $options
**Chosen:** $chosen
**Reason:** $reason
**Category:** $category
EOF
}

hook_warn() {
  local m
  m=$(printf '%s' "$2" | tr -d '\000-\010\013-\037' \
      | sed 's/\\/\\\\/g; s/"/\\"/g' \
      | awk '{ gsub(/\t/, "\\t"); if (NR > 1) printf "\\n"; printf "%s", $0 }')
  printf '{"systemMessage":"%s","hookSpecificOutput":{"hookEventName":"%s","additionalContext":"%s"}}\n' \
    "$m" "$1" "$m"
}

# Keep the existing narrowly scoped skill-bootstrap permission surface.
if [ "${BASH_SOURCE[0]}" = "$0" ]; then
  if [ "${1:-}" = resolve_config ]; then
    shift
    resolve_config "$@"
    exit 0
  fi
  echo "Usage: bash yaml-helper.sh resolve_config [--keys k1,k2,...] [system]" >&2
  exit 2
fi
