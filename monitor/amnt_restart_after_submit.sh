#!/bin/bash
cd $AIDBOT_DATA
for i in $(seq 1 120); do
  if grep -q "mineBatch" discover_out/amnt_mine.log; then
    sleep 5; pkill -f "^python3 amnt_mine.py"; pkill -f "$AIDBOT_HOME/amnt/km"; sleep 2
    python3 -c "import subprocess;subprocess.Popen(['bash','-c','cd $AIDBOT_DATA && TZ=Asia/Shanghai exec python3 amnt_mine.py >> discover_out/amnt_mine.out 2>&1'],start_new_session=True,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)"
    echo "$(date) restarted with patched script" >> discover_out/amnt_restart.log; exit 0
  fi; sleep 15
done
echo "$(date) no submit within 30min, not restarted" >> discover_out/amnt_restart.log
