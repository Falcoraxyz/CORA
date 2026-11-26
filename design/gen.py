import json,re,sys
t=open('../DESIGN.md').read()
tok={m[0]:(m[1],m[2]) for m in re.findall(r'^\| `(\w+)` \| `(#\w{6})` \| `(#\w{6})` \|',t,re.M)}
assert len(tok)==14,len(tok)
S=[{"command":"variable.createCollection","params":{"name":"TeamDeck","modes":["Dark","Light"]}}]
for n,(d,l) in tok.items():
    S.append({"command":"variable.create","params":{"collection":"TeamDeck","name":n,"type":"color","values":{"Dark":d,"Light":l}}})
c={k:v[0] for k,v in tok.items()}
def box(name,x,y,w,h,fill,r=0):
    S.append({"command":"node.create","params":{"type":"rectangle","name":name,"x":x,"y":y,"width":w,"height":h}})
    p={"fills":[c[fill]]}
    if r:p["cornerRadius"]=r
    S.append({"command":"node.set","params":p})
def text(s,x,y,size=13,fill="foreground"):
    S.append({"command":"node.create","params":{"type":"text","x":x,"y":y,"text":s}})
    S.append({"command":"node.set","params":{"fills":[c[fill]],"fontSize":size}})
def dot(x,y,fill):
    S.append({"command":"node.create","params":{"type":"ellipse","name":"status","x":x,"y":y,"width":8,"height":8}})
    S.append({"command":"node.set","params":{"fills":[c[fill]]}})
W,H=1440,900
box("Window",0,0,W,H,"background")
box("Title bar",0,0,W,36,"panel"); text("nama-app · repo",52,10); text("2 jalan · 1 limit",1200,10,12,"muted")
box("App rail",0,36,40,840,"panel")
for i,l in enumerate("WTARS"):
    if i==0: box("Rail active",6,46,28,28,"accent",6)
    text(l,15,52+i*40,13,"foreground" if i==0 else "muted")
box("Left sidebar",40,36,280,840,"panel"); text("ROSTER",56,52,11,"muted")
agents=[("lead","Lead","working","Bekerja","Koordinasi","T-013"),("backend","Coder","limit","Limit","API dan database","T-014"),("tester","Tester","idle","Idle","Tes","T-015")]
for i,(n,role,s,label,focus,task) in enumerate(agents):
    y=76+i*92
    if i==0: box("Selected card",48,y,264,82,"accent",10)
    dot(58,y+14,s); text(n,74,y+9,14); text(role,258,y+10,12,"muted")
    text(focus,74,y+32,12,"muted"); text(f"{task} · {label}",74,y+54,12,s)
text("+ Agent",56,360,13,"muted")
box("Tab row",320,36,770,32,"panel")
for i,(n,_,s,*r) in enumerate(agents):
    x=332+i*130
    if i==0: box("Active tab",x-8,36,120,32,"background")
    dot(x,48,s); text(n,x+16,44)
box("Lead terminal title",336,82,200,20,"background"); text("Panel Lead",336,82,13,"muted")
text("(terminal opencode)",336,120,13,"muted")
box("Focus ring",322,70,462,2,"ring")
box("Command box",336,820,434,40,"accent",6); text("Perintah ke Lead…",350,832,13,"muted")
box("Split vertical",784,68,1,808,"divider")
dot(800,86,"limit"); text("backend · Limit",816,81); text("Tersimpan a1b2c3d. Handoff T-014 siap.",800,120,12,"success")
box("Button primary",800,148,88,28,"foreground",6); S.append({"command":"node.create","params":{"type":"text","x":820,"y":154,"text":"Alihkan"}}); S.append({"command":"node.set","params":{"fills":[c["background"]],"fontSize":13}})
text("Tunggu",908,154,13)
box("Split horizontal",785,462,305,1,"divider"); dot(800,482,"idle"); text("tester · Idle",816,477)
text("(terminal opencode)",800,516,13,"muted")
box("Right sidebar",1090,36,350,840,"panel")
for i,n in enumerate(["Tugas","Checkpoint","Git","Vault","Pesan"]):
    text(n,[1106,1168,1262,1308,1362][i],46,12,"foreground" if i==0 else "muted")
box("Tab underline",1106,66,36,2,"ring")
for i,(a,b) in enumerate([("T-014 · API login","Dialihkan · menunggu pilihan"),("T-015 · Tes login","Antre")]):
    y=84+i*70; box("Task card",1102,y,326,60,"background",10); text(a,1116,y+10); text(b,1116,y+34,12,"muted")
box("Status bar",0,876,W,24,"panel"); text("Checkpoint terakhir 18:42 · a1b2c3d · belum di-push",12,881,11,"muted")
S+= [{"command":"variable.export","params":{"format":"css","path":"tokens.css"}},
     {"command":"variable.export","params":{"format":"json","path":"tokens.variables.json"}}]
json.dump(S,open('script.json','w'),ensure_ascii=False,indent=1); print(len(S),"steps")
