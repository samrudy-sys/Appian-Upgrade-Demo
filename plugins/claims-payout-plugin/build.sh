#!/usr/bin/env bash
set -euo pipefail

STRICT_25_1=false
if [[ "${1:-}" == "--strict-25.1" ]]; then
  STRICT_25_1=true
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="$SCRIPT_DIR/target/classes"
TEST_DIR="$SCRIPT_DIR/target/test-classes"
rm -rf "$SCRIPT_DIR/target"
mkdir -p "$BUILD_DIR" "$TEST_DIR"

echo "==> Compiling Appian SDK stubs..."
javac -d "$BUILD_DIR" $(find "$SCRIPT_DIR/sdk-stubs" -name "*.java")

echo "==> Compiling Claims Payout Smart Service plugin..."
JAVAC_FLAGS=(-cp "$BUILD_DIR" -d "$BUILD_DIR" -Xlint:deprecation)
if [[ "$STRICT_25_1" == "true" ]]; then
  JAVAC_FLAGS+=(-Werror)
fi
javac "${JAVAC_FLAGS[@]}" $(find "$SCRIPT_DIR/src/main/java" -name "*.java")

if [[ "$STRICT_25_1" == "true" ]]; then
  echo "==> Checking appian-plugin.xml minimum Appian version..."
  if ! grep -q 'min="25.1' "$SCRIPT_DIR/src/main/resources/appian-plugin.xml"; then
    echo "FAIL: appian-plugin.xml must target min=\"25.1.x\" for Appian 25.1 compatibility" >&2
    exit 1
  fi
fi

echo "==> Compiling & running unit tests..."
javac -cp "$BUILD_DIR" -d "$TEST_DIR" $(find "$SCRIPT_DIR/src/test/java" -name "*.java")
java -cp "$BUILD_DIR:$TEST_DIR" com.enterprise.appian.claims.CalculatePayoutSmartServiceTest
