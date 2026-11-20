S=/mnt/user-data/outputs/AI_BP_TELEFON/01_forras_pdf; F=/home/claude/work/full
while read code a b ncol; do
  python3 batch.py $S/$code/BPTEL_$code.pdf $a $b $ncol 1 $F/$code 2>/dev/null | tail -1
done <<LIST
1945-04_beturendes 9 28 2
1945-07_beturendes 17 52 2
1946-01_potfuzet 7 76 4
1945-10_beturendes 21 102 2
1945-10_potfuzet 7 172 2
1941-06_ceges-szaknevsor 7 30 3
LIST
