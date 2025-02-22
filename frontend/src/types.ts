 interface Device {
    id: string,
    description: string,
    status: DeviceStatus,
    protocol_type: string,
    
}


export const enum DeviceStatus {
    OFFLINE = 0,
    ONLINE = 1,
    ERROR = 2,
    CONNECTING = 3,
  }

export type {Device}