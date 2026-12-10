# -*- coding: utf-8 -*-
"""71 bölümlü mevcut konudaki ek parti dağılımını offset farkından ölç."""
import json
import subprocess
from confluent_kafka import Consumer, TopicPartition
from olcum import ekle

topic = "web-loglari"
consumer = Consumer({"bootstrap.servers": "kafka:29092", "group.id": "z8-dagilim-olcum",
                     "enable.auto.commit": False})
meta = consumer.list_topics(topic, timeout=30).topics[topic]
parts = sorted(meta.partitions)
def highs():
    return {p: consumer.get_watermark_offsets(TopicPartition(topic, p), timeout=30, cached=False)[1] for p in parts}
before = highs()
cmd = ["python", "uretici/uretici.py", "--grup", "B231210372", "--sablon", "log",
       "--konu", topic, "--hiz", "1000", "--sure", "20"]
proc = subprocess.run(cmd, text=True, capture_output=True, check=True)
after = highs()
consumer.close()
counts = {str(p): after[p] - before[p] for p in parts}
total = sum(counts.values())
maximum = max(counts.values())
result = {"komut": " ".join(cmd), "uretici_ciktisi": proc.stdout, "bolumler": len(parts),
          "toplam_mesaj": total, "bolum_basina_mesaj": counts, "en_dolu": maximum,
          "en_dolu_bolu_ortalama": maximum / (total / len(parts)), "en_dolu_yuzde": 100 * maximum / total}
condition = "71 bolum; uretici hiz 1000; sure 20; offset farki; ayni anahtar"
for name in ("bolumler", "toplam_mesaj", "en_dolu", "en_dolu_bolu_ortalama", "en_dolu_yuzde"):
    ekle("adim-04", "Z8 dagilim " + name, condition, 1, result[name], "%" if name.endswith("yuzde") else "oran" if name.endswith("ortalama") else "adet")
with open("/kit/kanit/adim04-kafka-dagilim71.json", "w", encoding="utf-8") as out:
    json.dump(result, out, ensure_ascii=False, indent=2)
print(json.dumps({k: v for k, v in result.items() if k not in ("bolum_basina_mesaj", "uretici_ciktisi")}, ensure_ascii=False))
