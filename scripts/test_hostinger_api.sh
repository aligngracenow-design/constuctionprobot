#!/bin/bash
# Hostinger API DNS setup
TOKEN="Mnxe"
BASE="https://api.hostinger.com"

echo "Testing /v1/domains:"
curl -s -o /dev/null -w "HTTP %{http_code}\n" \
  -H "Authorization: Bearer $TOKEN" \
  "$BASE/v1/domains" 2>/dev/null

echo "Testing /api/v2/dns/zones:"
curl -s -o /dev/null -w "HTTP %{http_code}\n" \
  -H "Authorization: Bearer $TOKEN" \
  "$BASE/api/v2/dns/zones" 2>/dev/null

echo "Testing /v1/dns:"
curl -s -o /dev/null -w "HTTP %{http_code}\n" \
  -H "Authorization: Bearer $TOKEN" \
  "$BASE/v1/dns" 2>/dev/null

echo "Done"