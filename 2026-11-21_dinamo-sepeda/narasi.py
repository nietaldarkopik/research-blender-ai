import json
T=[("HOOK","Lampu sepeda ini menyala tanpa satu baterai pun."),
("BODY","Masalahnya, lampu butuh listrik, sepeda cuma punya putaran roda."),
("BODY","Kuncinya, magnet yang bergerak di dekat kumparan kawat memunculkan listrik."),
("BODY","Maka di dalam dinamo, magnet berputar di tengah kumparan tembaga."),
("BODY","Tapi roda sepeda berputar terlalu pelan untuk memutar magnet itu."),
("BODY","Solusinya, roda kecil di ujung dinamo ditempelkan ke dinding ban."),
("BODY","Karena jauh lebih kecil, roda itu berputar puluhan kali lebih cepat dari ban."),
("BODY","Permukaannya bergerigi, supaya menggigit ban dan tidak selip."),
("BODY","Siang hari, dinamo cukup diayunkan menjauh, agar kayuhan ringan."),
("BODY","Makin cepat kamu mengayuh, makin terang lampunya."),
("PAYOFF","Ternyata begini, saat sepeda berhenti, lampunya padam, karena listriknya lahir dari roda, bukan baterai.")]
shots=[{"id":"SHOT_%03d"%(i+1),"scene":s,"text":t,"voice_id":"clipwize-server-default (id)","audio_file":"audio/SHOT_%03d.wav"%(i+1)} for i,(s,t) in enumerate(T)]
json.dump({"shots":shots},open("narasi.json","w"),ensure_ascii=False,indent=2)
for s in shots: open("audio/%s.txt"%s["id"],"w").write(s["text"])
print(sum(len(t.split()) for _,t in T),"kata")
