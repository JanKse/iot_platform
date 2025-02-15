from .base_protocol import CommProtocol
import paho.mqtt.client as mqtt
from typing import Dict, Any
import asyncio
from ..model.model import (MongoDeviceData)
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timezone
from ..crud.devices import write_data
from pydantic import UUID4
from .scheduler import JobScheduler


class MQTTProtocol(CommProtocol):
    def __init__(self):
        self.client = mqtt.Client()
        self.connected = False
        self._device_data: Dict[UUID4, float] = {}
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self.client.on_disconnect = self._on_disconnect

    
    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self.connected = True
            print("Broker connected")
            return
        print(f"Can not connect to broker, reason: {rc}")

    def _on_message(self, client, userdata, msg):
        """
        Callback function for handling incoming MQTT messages.
        Updates the sensor_data dictionary with new values.
        """
        # Extracting name of device from topic
        # Format: devices/device_id/measerument
        try:
            topic_parts = msg.topic.split('/')
            if len(topic_parts) != 3:
                self.logger.error(f"Invalid topic format: {msg.topic}")
                return
            
            measerument = topic_parts[2]
            value = float(msg.payload.decode())
                
            # update data
            self._device_data[measerument] = value

        except Exception as e:
            self.logger.error(f"Error processing message: {e}")

    def _on_disconnect(self, client, userdata, rc):
        if rc == 0:
            self.connected = False
            print("Broker disconnected")

    async def connect(self, config: Dict[str, Any]) -> bool:
        try:
            broker = config.get("broker","localhost")
            port = config.get("port",1883)
            topic = config.get("topic","#")

            #connect to broker
            self.client.connect(broker, port)
            self.client.subscribe(topic)
            self.client.loop_start()

            #wait for connection
            for _ in range(10):
                if self.connected:
                        return True
                await asyncio.sleep(0.5)
            return False
        except Exception as e:
            print(e)
            return False
        
    async def disconnect(self):
        self.client.loop_stop()
        self.client.disconnect()
        self.connected = False


    async def send_data(self, data):
        raise NotImplementedError

    async def recieve_data(self):
        raise NotImplementedError

    async def collect_and_save_data(self, id: UUID4, mongo_engine: AsyncIOMotorClient, scheduler: JobScheduler):
        """Metóda pre zber dát z konkrétneho zariadenia - volaná z manažéra"""
        if not self.connected or not self.client:
            return None
        
        try:
            device_data = MongoDeviceData(id=str(id),timestamp=datetime.now(timezone.utc) ,values=self._device_data)
            await write_data(device_data=device_data, mongo_engine=mongo_engine)
        except Exception as e:
            scheduler.remove_job(f'data_collector_{id}')
            print(f"Mqtt error: {e}" )