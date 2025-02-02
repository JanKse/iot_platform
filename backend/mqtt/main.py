import paho.mqtt.client as mqtt
import time
import math



MQTT_BROKER = "192.168.137.128"
MQTT_PORT = "1883"

class MQQTSimulator:
    def __init__(self,sim_id: str, broker: str = 'localhost', port: int = 1883):
        self.client = mqtt.Client()
        self.device_id = sim_id  # Generování náhodného ID zařízení
        self.client.connect(broker, port)
        
    def generate_cosine_value(self, amplitude, period, offset):
        current_time = time.time()
        return amplitude * math.cos(2 * math.pi * current_time / period) + offset
    
    def simulate_and_publish(self):
        while True:
            temperature = self.generate_cosine_value(
                amplitude=5,   
                period=3600,  
                offset=20      
            )
            
            humidity = self.generate_cosine_value(
                amplitude=10,  
                period=1800,  
                offset=50      
            )
            
            pressure = self.generate_cosine_value(
                amplitude=5,   
                period=3600,  
                offset=1013    
            )
            
            # Publikování s ID zařízení v topicu
            self.client.publish(f'devices/{self.device_id}/temperature', f'{temperature:.2f}')
            self.client.publish(f'devices/{self.device_id}/humidity', f'{humidity:.2f}')
            self.client.publish(f'devices/{self.device_id}/pressure', f'{pressure:.2f}')
            
            print(f'Zařízení {self.device_id}: Teplota {temperature:.2f}°C, Vlhkost {humidity:.2f}%, Tlak {pressure:.2f} hPa')
            
            time.sleep(5)




if __name__ == '__main__':
    simulator = MQQTSimulator(sim_id='30e489c1-7c16-488a-a550-1c119c901162', broker=MQTT_BROKER, port=int(MQTT_PORT))
    simulator.simulate_and_publish()