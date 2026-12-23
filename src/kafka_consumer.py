import json
from pathlib import Path
from kafka import KafkaConsumer
from config import RAW_DIR

out = RAW_DIR / "kafka_sensor_events.jsonl"
consumer = KafkaConsumer("factory-sensors", bootstrap_servers="localhost:9092", auto_offset_reset="earliest", enable_auto_commit=True, value_deserializer=lambda x: json.loads(x.decode("utf-8")), consumer_timeout_ms=30000)
count = 0
with out.open("a", encoding="utf-8") as f:
    for message in consumer:
        f.write(json.dumps(message.value) + "\n")
        count += 1
consumer.close()
print(f"Saved {count} messages to {out}")
