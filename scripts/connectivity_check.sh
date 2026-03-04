#!/usr/bin/env bash
# connectivity_check.sh — verify reachability of all configured external services.
#
# Usage:
#   bash scripts/connectivity_check.sh
#
# Reads service URLs from environment variables (or .env in the repo root).
# Exits 0 if all configured services pass; exits 1 if any fail.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"

# Load .env if present
if [ -f "$REPO_ROOT/.env" ]; then
  set -a
  # shellcheck disable=SC1091
  source "$REPO_ROOT/.env"
  set +a
fi

PASS_COUNT=0
FAIL_COUNT=0
SKIP_COUNT=0

_check_service() {
  local name="$1"
  local url="$2"
  local use_auth="${3:-false}"

  if [ -z "$url" ]; then
    echo "SKIP $name (URL not configured)"
    SKIP_COUNT=$((SKIP_COUNT + 1))
    return
  fi

  # --- DNS resolution ---
  local host
  host="$(echo "$url" | awk -F[/:] '{print $4}')"

  if ! (nslookup "$host" >/dev/null 2>&1 || host "$host" >/dev/null 2>&1 || getent hosts "$host" >/dev/null 2>&1); then
    echo "FAIL $name (DNS resolution failed for: $host)"
    FAIL_COUNT=$((FAIL_COUNT + 1))
    return
  fi

  # --- TLS handshake + HTTP health check ---
  local curl_args=(-s -o /dev/null -w "%{http_code}" --max-time 10 --connect-timeout 5)

  if [ "$use_auth" = "true" ] && [ -n "${SERVICE_AUTH_TOKEN:-}" ]; then
    curl_args+=(-H "Authorization: Bearer $SERVICE_AUTH_TOKEN")
  fi

  local status
  status="$(curl "${curl_args[@]}" "$url/health" 2>/dev/null || echo "000")"

  if [[ "$status" =~ ^2 ]]; then
    echo "PASS $name"
    PASS_COUNT=$((PASS_COUNT + 1))
  else
    echo "FAIL $name (HTTP $status from $url/health)"
    FAIL_COUNT=$((FAIL_COUNT + 1))
  fi
}

echo "=== Service Connectivity Check ==="
_check_service "regex_service" "${REGEX_SERVICE_URL:-}"  "true"
_check_service "nlp_service"   "${NLP_SERVICE_URL:-}"    "true"
_check_service "opensearch"    "${OPENSEARCH_URL:-}"     "false"

echo ""
echo "Results: $PASS_COUNT passed, $FAIL_COUNT failed, $SKIP_COUNT skipped"

[ "$FAIL_COUNT" -eq 0 ]
