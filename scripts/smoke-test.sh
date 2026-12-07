#!/usr/bin/env bash
# End-to-end check of the food delivery flow: log in -> browse -> order -> save.
# Docker Compose:  ./scripts/smoke-test.sh
# Kubernetes:      start the port-forwards from k8s/app/README.md, then run the same command.
set -euo pipefail

USERS=${USERS_URL:-http://localhost:8001}
RESTAURANTS=${RESTAURANTS_URL:-http://localhost:8002}
ORDERS=${ORDERS_URL:-http://localhost:8003}
EMAIL="demo-$(date +%s)@example.com"
json() { python3 -c "import sys,json; d=json.load(sys.stdin); print($1)"; }

echo "== 1. Register and log in (User Service)"
curl -sf -X POST "$USERS/users/register" -H 'Content-Type: application/json' \
  -d "{\"email\":\"$EMAIL\",\"full_name\":\"Demo Customer\",\"password\":\"secret123\"}" >/dev/null
TOKEN=$(curl -sf -X POST "$USERS/users/login" -H 'Content-Type: application/json' \
  -d "{\"email\":\"$EMAIL\",\"password\":\"secret123\"}" | json 'd["access_token"]')
echo "   logged in as $EMAIL"

echo "== 2. Add a restaurant and browse (Restaurant Service)"
R=$(curl -sf -X POST "$RESTAURANTS/restaurants" -H 'Content-Type: application/json' \
  -d '{"name":"Mama Kitchen","cuisine":"Nigerian","menu":[{"name":"Jollof Rice","price":12.5},{"name":"Suya","price":8}]}')
RID=$(echo "$R" | json 'd["id"]')
JOLLOF=$(echo "$R" | json 'd["menu"][0]["id"]')
SUYA=$(echo "$R" | json 'd["menu"][1]["id"]')
curl -sf "$RESTAURANTS/restaurants?cuisine=nigerian" | json '"   open restaurants: " + ", ".join(r["name"] for r in d)'

echo "== 3+4. Place an order (Order Service -> User Service + Restaurant Service)"
curl -sf -X POST "$ORDERS/orders" -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d "{\"restaurant_id\":\"$RID\",\"items\":[{\"item_id\":\"$JOLLOF\",\"quantity\":2},{\"item_id\":\"$SUYA\",\"quantity\":1}]}" \
  | json '"   order #%s %s at %s, total $%s" % (d["id"], d["status"], d["restaurant_name"], d["total"])'

echo "== 5. Closed restaurant is refused"
curl -sf -X PATCH "$RESTAURANTS/restaurants/$RID" -H 'Content-Type: application/json' -d '{"is_open":false}' >/dev/null
CODE=$(curl -s -o /dev/null -w '%{http_code}' -X POST "$ORDERS/orders" -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' -d "{\"restaurant_id\":\"$RID\",\"items\":[{\"item_id\":\"$JOLLOF\",\"quantity\":1}]}")
if [ "$CODE" != "409" ]; then
  echo "Expected HTTP 409 but received HTTP $CODE"
  exit 1
fi

echo "   HTTP $CODE - closed restaurant correctly rejected the order"

echo "== 6. My orders"
curl -sf "$ORDERS/orders" -H "Authorization: Bearer $TOKEN" | json '"   %d order(s) saved" % len(d)'
echo "All checks passed."
