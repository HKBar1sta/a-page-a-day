"""Regenerate src/cal.json (lunar months and solar terms). Change the years below to extend it.
Two libraries are compared day by day, and solar terms are checked against the sun's position."""
import json,datetime as D
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
from lunar_python import Solar
from lunardate import LunarDate
terms="小寒 大寒 立春 雨水 驚蟄 春分 清明 穀雨 立夏 小滿 芒種 夏至 小暑 大暑 立秋 處暑 白露 秋分 寒露 霜降 立冬 小雪 大雪 冬至".split()
import math
def sunlong(jd):
    T=(jd-2451545)/36525;L=280.46646+36000.76983*T+.0003032*T*T;M=math.radians(357.52911+35999.05029*T)
    C=(1.914602-.004817*T)*math.sin(M)+(.019993-.000101*T)*math.sin(2*M)+.000289*math.sin(3*M)
    O=math.radians(125.04-1934.136*T);return (L+C-.00569-.00478*math.sin(O))%360
out={};bad=0
for y in range(2026,2041):
    row=[]
    d=D.date(y,1,1)
    while d.year==y:
        s=Solar.fromYmd(d.year,d.month,d.day).getLunar();l=LunarDate.fromSolarDate(d.year,d.month,d.day)
        if (abs(s.getMonth()),s.getDay(),s.getMonth()<0)!=(l.month,l.day,bool(l.isLeapMonth)): bad+=1;print('lunar diff',d)
        if s.getJieQi(): row.append(d)
        d+=D.timedelta(1)
    assert len(row)==24,(y,len(row))
    for i,dd in enumerate(row):
        tgt=(285+15*i)%360
        jd0=dd.toordinal()+1721424.5-8/24
        a=(sunlong(jd0)-tgt+180)%360-180;b=(sunlong(jd0+1)-tgt+180)%360-180
        if not(a<=0<b): print('term check',dd,terms[i],round(a,3),round(b,3))
    out[y]=''.join(chr(48+r.day) if r.day<10 else chr(55+r.day) for r in row)
# lunar months start list
ms=[]
d=D.date(2025,12,1)
while d<D.date(2041,3,1):
    l=LunarDate.fromSolarDate(d.year,d.month,d.day)
    if l.day==1: ms.append([(d-D.date(2025,12,1)).days,l.month*(-1 if l.isLeapMonth else 1),l.year])
    d+=D.timedelta(1)
json.dump({'terms':out,'ms':ms},open(ROOT/'src/cal.json','w'))
print('lunar disagreements:',bad,'| lunar months:',len(ms))
