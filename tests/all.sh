#!/bin/bash
# Runs every test, some of them side by side (about 2 minutes). Shows the time of each one, then ALL GOOD or what is wrong.
cd "$(dirname "$0")" && mkdir -p out && rm -f out/*.txt
most=$(( $(nproc) + 2 ))                               # how many tests at the same time
t(){ local a=$SECONDS; timeout 100 "${@:2}" > "out/$1.txt" 2>&1 || echo "FAIL $1 stopped (code $?)" >> "out/$1.txt"; echo "$1 $((SECONDS-a))s $(tail -n 1 "out/$1.txt" | cut -c1-140)"; }
go(){ while [ "$(jobs -rp | wc -l)" -ge "$most" ]; do wait -n; done; t "$@" & }
go words python3 words.py
for i in 0 1 2; do for x in pages shop items motion; do PART=$i/3 go $x-$i node $x.js; done; done
for x in look read city photos dungeon locked focus address first sign; do go $x node $x.js; done
wait
if grep -hE "FAIL|LOOK|TOO LOW|Error|rror:" out/*.txt | grep -v "errors \[\]" | head -${1:-25} | grep .; then echo NOT GOOD; exit 1; else echo "ALL GOOD: $(ls out/*.txt | wc -l) tests"; fi
