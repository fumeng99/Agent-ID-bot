#!/bin/bash
cd $AIDBOT_DATA
out=$(timeout 300 python3 mint_many.py $1 $2 2>&1 | grep -E "^\(" )
echo "### $3 $1 $2" >> /tmp/batch_out.txt; echo "$out" >> /tmp/batch_out.txt
