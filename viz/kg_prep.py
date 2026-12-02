import json
d=json.load(open('viz_data.json'))
A='APOE4'
E='''P1.F1 A chol up
P1.F2 A lyschol up
P1.F3 A size up
P1.F4 A size up
P1.F5 A cath up
P1.F6 A auto down
P1.F7 A auto down
P1.F8 mbcd size rescue
P1.F9 statin lyschol rescue;statin size rescue
P1.F10 mbcd auto rescue
P1.F11 A auto down
P1.F12 A mito down
P1.F13 A ph up
P2.F1 A degr down
P2.F2 A degr down
P2.F3 A lamp down
P2.F4 A chol up
P2.F5 mbcd degr rescue;statin degr none
P2.F6 mbcd degr rescue
P2.F7 mbcd ph rescue
P2.F8 A chol up;mbcd chol down
P2.F9 A asyn up;A degr down
P3.F1 A lyschol up
P3.F2 A chol up
P3.F3 A lamp down;lamp lyschol up
P3.F4 A lgenes down
P3.F5 A efflux down
P3.F6 A chol up
P4.F1 A degr none
P4.F2 A size none
P4.F3 A lamp down
P4.F4 A chol up
P4.F5 A lyschol none
P4.F6 A tag up
P4.F7 A chol down;A efflux down
P5.F1 A ph down
P5.F2 A cath down
P5.F3 A ph down
P5.F4 A lprot change
P5.F5 tmed5 ph rescue
P5.F6 A lprot change
P6.F1 A degr down
P6.F2 A lmp down;abeta lmp down
P6.F3 A chol none
P6.F4 A auto none
P6.F5 A lprot down
P6.F6 A cath down
P6.F7 A lamp none
P7.F1 A ld up
P7.F2 A lipophagy down
P7.F3 A lipophagy change
P7.F4 A ld up
P8.F1 A lipofuscin up
P8.F2 A lipofuscin up
P8.F3 A lipofuscin up
P8.F4 pufa lipofuscin up
P8.F5 A tau up
P8.F6 A tag up
P8.F7 A cath none
P8.F8 A size none
P9.F1 A degr none
P9.F2 A degr down
P9.F3 A ph down
P9.F4 A size none
P9.F5 A lyschol up
P9.F6 A degr none;load degr down
P10.F1 A ld up
P10.F2 A neurite up
P10.F3 A efflux down
P10.F4 A lyschol none
P10.F5 A ld none
P11.F1 A ld up
P11.F2 A tag up
P11.F3 choline ld rescue
P11.F4 A tag up
P12.F1 A chol up
P12.F2 A degr down;A abeta up
P13.F1 A size up;A auto change;A ld change
P13.F2 A lprot change;A mito down'''
fx={}
for line in E.splitlines():
  i,rest=line.split(' ',1)
  fx[i]=[dict(zip(('s','t','e'),x.split())) for x in rest.split(';')]
for v in fx.values():
  for e in v:
    if e['s']=='A': e['s']=A
ids={f['id'] for f in d['findings']}
assert set(fx)==ids,(ids^set(fx))
for f in d['findings']: f['edges']=fx[f['id']]
d['design']=[['mbcd','chol','removes'],['statin','chol','lowers synthesis'],['load','chol','adds'],['npc1','lyschol','traps'],['choline','ld','reverses'],['pufa','tag','supplies'],['tmed5','lprot','is part of']]
# NPC1 used as context in P10
json.dump(d,open('kg_data.json','w'),ensure_ascii=False)
print('ok',sum(len(v) for v in fx.values()))
