#!/bin/bash
set -a
source ./env
set +a

curl -s -X GET http://localhost:4000/v1/models \
     -H "Authorization: Bearer $LITELLM_MASTER_KEY" | jq
