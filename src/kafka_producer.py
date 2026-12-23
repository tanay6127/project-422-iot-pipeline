import argparse, json, time
import pandas as pd
from kafka import KafkaProducer
from config import DEFAULT_INPUT

p = argparse.ArgumentParser()
p.add_argument("--input", default=str(DEFAULT_INPUT))
p.add_argument("--bootstrap", default="localhost:9092")
p.add_argument("--delay", type=float, default=0.05)
a = p.parse_args()
df = pd.read_csv(a.input)
producer = KafkaProducer(bootstrap_servers=a.bootstrap, value_serializer=lambda v: json.dumps(v, default=str).encode("utf-8"))
for row in df.to_dict(orient="records"):
    producer.send("factory-sensors", row)
    time.sleep(a.delay)
producer.flush(); producer.close()
print(f"Published {len(df)} sensor records to factory-sensors")
