#!/bin/bash
cd "$(dirname "$0")"; PY=../bpy-venv/bin/python
for c in "$@"; do
  case $c in
    bulbul) V=fq,side,fz; P=red,red,white; R=fq:.6,side:.6,fz:.8;;
    jeeta) V=fq,side,fz; P=white,white,white; R=fq:.6,side:.6,fz:.8;;
    police) V=fq,side; P=police,police; R=fq:.6,side:.6;;
    shaheen) V=fq,side,rq,fz,wz; P=white,silver,black,white,white; R=fq:.8,side:.8,rq:.6,fz:.8,wz:.8;;
    *) V=fq,side,rq,fz; P=white,silver,black,white; R=fq:.8,side:.8,rq:.6,fz:.8;;
  esac
  VOX=.0065 SPP=40 RESV=$R $PY build.py $c $V $P 2>&1 | grep -E "EXPORT|DONE|Error|Traceback" | sed "s/^/$c /"
done
