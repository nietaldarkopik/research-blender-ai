import json
T=[("HOOK","Lubang di cakram rem motormu ternyata bukan hiasan."),
("BODY","Masalah pertama, roda yang berputar kencang harus dihentikan."),
("BODY","Maka dipasang piringan baja di roda, yang dijepit dua kampas rem."),
("BODY","Tapi tenaga jarimu terlalu kecil untuk menjepit sekuat itu."),
("BODY","Solusinya minyak rem, yang meneruskan tekanan dari piston kecil di tuas ke piston besar di kaliper."),
("BODY","Karena pistonnya lebih besar, gaya jepitnya ikut berlipat."),
("BODY","Masalah baru, gesekan mengubah laju motor menjadi panas."),
("BODY","Kampas yang kepanasan melepaskan gas, yang terjebak bersama air di permukaan cakram."),
("BODY","Lapisan tipis itu membuat kampas sedikit melayang, dan cengkeramannya melemah."),
("PAYOFF","Ternyata begini, lubang-lubang itu adalah jalan keluar untuk gas, air, dan kotoran."),
("PAYOFF","Bonusnya cakram jadi lebih ringan, jadi setiap lubang itu menjaga remmu tetap menggigit.")]
shots=[{"id":"SHOT_%03d"%(i+1),"scene":s,"text":t,"voice_id":"clipwize-server-default (id)","audio_file":"audio/SHOT_%03d.wav"%(i+1)} for i,(s,t) in enumerate(T)]
json.dump({"shots":shots},open("narasi.json","w"),ensure_ascii=False,indent=2)
for s in shots: open("audio/%s.txt"%s["id"],"w").write(s["text"])
print(sum(len(t.split()) for _,t in T),"kata")
