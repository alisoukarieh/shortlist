#!/bin/zsh
# Double-click to open Shortlist. The server keeps running after this window closes.
cd "${0:A:h}" || exit 1
url=http://127.0.0.1:8377
if ! /usr/bin/python3 --version >/dev/null 2>&1; then
  echo "Your Mac needs one free tool from Apple. Press Install in the window that opens."
  echo "When it is done, double-click Start again."
  xcode-select --install 2>/dev/null
  exit 1
fi
mkdir -p .run
if ! curl -s -o /dev/null --max-time 5 $url/; then
  nohup /usr/bin/python3 -B app/shortlist.py >.run/log.txt 2>&1 &!
  for i in {1..50}; do curl -s -o /dev/null $url/ && break; sleep 0.2; done
fi
if curl -s -o /dev/null --max-time 5 $url/; then
  open $url
  echo "Shortlist is open in your browser. You can close this window."
else
  echo "Shortlist did not start. This is why:"; cat .run/log.txt
fi
