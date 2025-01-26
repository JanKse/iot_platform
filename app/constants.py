import os
from dotenv import load_dotenv

load_dotenv(override=True)

MONGO_CON_STRING = os.getenv('MONGO_CON_STRING')

PG_DBNAME=os.getenv('POSTGRES_DB')
PG_USER=os.getenv('POSTGRES_USER')
PG_PASWWORD=os.getenv('POSTGRES_PASSWORD')
PG_HOST=os.getenv('POSTGRES_HOST')
PG_PORT=os.getenv('POSTGRES_PORT')


MQTT_BROKER = os.getenv('MQTT_BROKER')
MQTT_PORT = os.getenv('MQTT_PORT')
MQTT_TOPIC = os.getenv('MQTT_TOPIC')
