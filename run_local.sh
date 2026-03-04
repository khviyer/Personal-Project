#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Create .env from example if it doesn't exist
if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env from .env.example"
fi

usage() {
  cat <<EOF
Usage: $(basename "$0") [COMMAND]

Commands:
  up          Start all services (default)
  down        Stop all services
  build       Rebuild all containers
  test        Run integration tests
  logs        Tail logs from all services
  restart     Restart all services
  clean       Stop services and remove volumes/images

EOF
  exit 0
}

CMD="${1:-up}"

case "$CMD" in
  up)
    echo "Starting all services..."
    docker compose up --build -d
    echo ""
    echo "Services running:"
    echo "  Evaluation Infra:        http://localhost:8001  (docs: http://localhost:8001/docs)"
    echo "  Dataset Manager:         http://localhost:8002  (docs: http://localhost:8002/docs)"
    echo "  Evaluation Microfrontend: http://localhost:3000"
    ;;
  down)
    echo "Stopping all services..."
    docker compose down
    ;;
  build)
    echo "Rebuilding all containers..."
    docker compose build --no-cache
    ;;
  test)
    echo "Running integration tests..."
    docker compose --profile test up --build --abort-on-container-exit integration_testing
    ;;
  logs)
    docker compose logs -f
    ;;
  restart)
    echo "Restarting all services..."
    docker compose down
    docker compose up --build -d
    ;;
  clean)
    echo "Cleaning up..."
    docker compose down -v --rmi local
    ;;
  -h|--help|help)
    usage
    ;;
  *)
    echo "Unknown command: $CMD"
    usage
    ;;
esac