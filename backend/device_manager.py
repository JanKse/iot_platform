import asyncio
from abc import ABC, abstractmethod
from typing import Dict, Optional, Any
from enum import Enum, auto
from dataclasses import dataclass
import paho.mqtt.client as mqtt
from pymodbus.client import AsyncModbusTcpClient
from pymodbus.exceptions import ModbusException
import json
from .tasks.scheduler import JobScheduler


class DeviceStatus(Enum):
    OFFLINE = auto()
    ONLINE = auto()
    ERROR = auto()
    CONNECTING = auto()

@dataclass
class DeviceConfig:
    dev_id: str
    protocol_type: str
    connection_params: Dict[str, Any]
    description: str = ""

class CommProtocol(ABC):
    @abstractmethod
    async def connect(self, config: Dict[str, Any]) -> bool:
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        pass

    @abstractmethod
    async def send_data(self, data: Any) -> bool:
        pass

    @abstractmethod
    async def recieve_data(self) -> Optional[Any]:
        pass


class MQTTProtocol(CommProtocol):
    def __init__(self):
        self.client = mqtt.Client()
        self.connected = False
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
        message = {
            "topic": msg.topic,
            "payload": msg.payload.decode()
        }
        print(message)
        print(f"Topic: {msg.topic}, Message: {msg.payload.decode()}")

    def _on_disconnect(self):
        self.je_pripojeny = False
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
        self.je_pripojeny = False


    async def send_data(self, data):
        pass

    async def recieve_data(self):
        pass

class ModbusProtocol(CommProtocol):
    def __init__(self):
        self.client: Optional[AsyncModbusTcpClient] = None
        self.connected = False

    async def connect(self, config: Dict[str, Any]) -> bool:
        try:

            host = config.get('host', 'localhost')
            port = config.get('port', 502)
            self.client = AsyncModbusTcpClient(
                host=host,
                port=port,
                timeout=3,
                reconnect_delay=0
            )
            await self.client.connect()
            if self.client.connected:
                self.connect = True
                print(f"Connected to Modbus server {host}:{port}")
                return True

            return False
        except Exception as e:
            print(f"Error while connecting to Modbus server: {e}")
            return False

    async def disconnect(self) -> bool:
        if self.client:
            self.client.close()

        if not self.client.connected:
            self.connected = False 
            return True
        
        return False

    async def send_data(self, data):
        pass

    async def recieve_data(self) -> Optional[Any]:
        if not self.connected or not self.client:
            return None
        
        try:
            rr = await self.client.read_holding_registers(0, count=3, slave=1)
        
            values = {
                "temperature": rr.registers[0],
                "humidity": rr.registers[1],
                "pressure": rr.registers[2]
            }
        
            if not rr.isError():
                print(values)
            return None
        
        except ModbusException as e:
            print(f"Modbus chyba: {e}")
            return None
        

class DeviceManager:
    def __init__(self):
        self._protocols = {
            "mqtt": MQTTProtocol,
            "modbus": ModbusProtocol
        }
        self._devices: Dict[str, Any] = {}
        self._scheduler = JobScheduler()

    async def add_device(self, dev_config:DeviceConfig) -> bool:
        if dev_config.dev_id in self._devices:
            return False
        
        if dev_config.protocol_type not in self._protocols:
            return False
        

        protocol_class = self._protocols[dev_config.protocol_type]
        protocol = protocol_class()
        
        self._devices[dev_config.dev_id] = {
            "config": dev_config,
            "protocol": protocol,
            "status": DeviceStatus.OFFLINE
        }
        return True
    
    def get_devices(self) -> Dict[str, Any]:
        return self._devices
    
    async def connect_device(self, dev_id:str) -> bool:
        if dev_id not in self._devices:
            return False
        
        device = self._devices[dev_id]
        device["status"] = DeviceStatus.CONNECTING

        try:
            result = await device["protocol"].connect(device["config"].connection_params)
            if not result:
                device["status"] = DeviceStatus.ERROR
                return False
            
            device["status"] = DeviceStatus.ONLINE
            return True
        except Exception as e:
            print(f"Chyba pri pripájaní zariadenia {dev_id}: {e}")
            device["status"] = DeviceStatus.ERROR
            return False
        
    async def disconnect_device(self, dev_id:str) -> bool:
        if dev_id not in self._devices:
            return False
        
        device = self._devices[dev_id]
        await device["protocol"].disconnect()
        device["status"] = DeviceStatus.OFFLINE
        return True