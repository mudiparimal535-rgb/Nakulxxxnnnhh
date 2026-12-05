#!/data/data/com.termux/files/usr/bin/sh
# क्रैश होने पर 3 सेकंड बाद अपने-आप दोबारा चालू (Termux / Linux)
cd "$(dirname "$0")"
while true; do
  python master_runner.py
  echo "⚠️ रनर बंद हुआ (exit=$?) — 3 सेकंड में दोबारा चालू..."
  sleep 3
done
