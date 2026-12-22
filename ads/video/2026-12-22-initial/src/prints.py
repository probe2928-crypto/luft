"""INITIAL 인쇄면을 스토어 생성기(ops/handoff/.../gen.py = src/luftgen.py)의 art_initial 그대로 이니셜만 바꿔 만든다 → work/print-<ini>.svg"""
import sys, json
sys.path.insert(0,'src'); import luftgen as g
INIS=["S.J","H.Y","M.K","J.W","D.A","K.S.J"]
for i in INIS:
    open(f"work/print-{i.replace('.','')}.svg","w").write(g.svg_print("initial",{"initials":i}))
print("ok")
