#!/bin/zsh
# Daily (launchd com.leoliu.site-daily, 17:30): refresh the "latest" grid and push only when it changed.
# One result line per run goes to tools/site.log:  <time> OK|SKIP|ERROR <detail>
cd /Users/leoliu/mimipaopao-site || exit 1
LOG=tools/site.log
stamp() { date "+%Y-%m-%d %H:%M"; }
out=$(/usr/bin/python3 -I tools/build.py 2>&1) || { echo "$(stamp) ERROR build: ${out##*$'\n'}" >> $LOG; exit 1; }
if git diff --quiet -- index.html; then
  echo "$(stamp) SKIP no new public Shorts" >> $LOG; exit 0
fi
git commit -q -m "更新最新作品 $(date +%F)" -- index.html || { echo "$(stamp) ERROR commit" >> $LOG; exit 1; }
p=$(git push -q origin main 2>&1) || { echo "$(stamp) ERROR push: ${p##*$'\n'}" >> $LOG; exit 1; }
echo "$(stamp) OK pushed $(git rev-parse --short HEAD)" >> $LOG
