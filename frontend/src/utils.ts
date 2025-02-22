
import { DeviceStatus } from "./types"

function getStatusString(status: DeviceStatus){
    switch(status) { 
        case DeviceStatus.OFFLINE:      { return "Offline"  } 
        case DeviceStatus.ONLINE:       { return "Online" }
        case DeviceStatus.ERROR:        { return "Error"} 
        case DeviceStatus.CONNECTING:   { return "Connecting"} 
        default:                        { return "Error" } 
     } 
}


export {getStatusString}