#!/bin/bash
cd "$(dirname "$0")"
PY=${PY:-python3}
for c in shaheen raftaar badshah dala pahalwan chhotu; do
  VOX=.0065 SPP=40 RESV=fq:.8,side:.8,rq:.6 $PY build.py $c fq,side,rq white,silver,black 2>&1 | grep -E "EXPORT|DONE|Error|Traceback" | sed "s/^/$c /"
done
for c in bulbul:red jeeta:white police:police; do id=${c%%:*}; p=${c##*:}
  VOX=.007 SPP=32 RESV=fq:.6,side:.6 $PY build.py $id fq,side $p,$p 2>&1 | grep -E "EXPORT|DONE|Error|Traceback" | sed "s/^/$id /"
done
echo ALLDONE
