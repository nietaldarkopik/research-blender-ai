import json
T=[("HOOK","Tulang punggung gedung ini bukan kolom, tapi lubang lift."),
("BODY","Angin mendorong gedung dari samping, sementara kolom cuma kuat menahan beban ke bawah."),
("BODY","Maka dibangun tabung beton dari fondasi sampai atap, berisi lift dan tangga: dinding inti."),
("BODY","Tapi pintu lift membolongi dinding, dan lubang itu titik lemahnya."),
("BODY","Karena itu, di atas setiap pintu dipasang balok pendek bertulangan menyilang."),
("BODY","Saat gempa, balok itu retak duluan dan menyerap energi, supaya dindingnya selamat."),
("BODY","Tapi angin mendorong lantai, jadi pelat lantai menyalurkannya ke dinding inti."),
("BODY","Kalau inti letaknya miring dari pusat, seluruh lantai ikut terpuntir."),
("BODY","Maka inti dibuat simetris di tengah denah."),
("BODY","Dan inti dicor lebih dulu, dengan cetakan yang naik sendiri."),
("PAYOFF","Ternyata begini, gedung setinggi itu berdiri tegak karena tabung di tengahnya.")]
shots=[{"id":"SHOT_%03d"%(i+1),"scene":s,"text":t,"voice_id":"clipwize-server-default (id)","audio_file":"audio/SHOT_%03d.wav"%(i+1)} for i,(s,t) in enumerate(T)]
json.dump({"shots":shots},open("narasi.json","w"),ensure_ascii=False,indent=2)
for s in shots: open("audio/%s.txt"%s["id"],"w").write(s["text"])
print(sum(len(t.split()) for _,t in T),"kata")
