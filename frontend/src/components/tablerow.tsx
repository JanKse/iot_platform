import { Device } from "../types"
import { Microchip, Workflow, ExternalLink, Trash2, EllipsisVertical } from "lucide-react"
import {Link } from '@tanstack/react-router'
import { getStatusString } from "../utils"
import { DropdownMenu,
        DropdownMenuContent,
        DropdownMenuItem,
        DropdownMenuLabel,
        DropdownMenuSeparator,
        DropdownMenuTrigger, } from "./ui/dropdown-menu"




export default function TableRow({device}: {device:Device}){
    return (
        <>
            <tr className="rounded-lg hover:bg-zinc-100 dark:hover:bg-zinc-800/50 transition-all duration-200">
                   
                   
                    <td className="px-6 py-4 flex items-center gap-2">
                        <div><Microchip className="w-3.5 h-3.5 text-zinc-900 dark:text-zinc-50"/></div>
                        <span>{device.id}</span>
                        
                    </td>
                    
                    <td className="px-6 py-4">
                        {device.description}
                    </td>
                    <td className="px-6 py-4">
                        {device.protocol_type}
                    </td>
                    <td className="px-6 py-4">
                        {getStatusString(device.status)}
                    </td>
                    <td className="px-6 py-4 flex flex-row gap-1 justify-end">

                        <DropdownMenu>
                            <DropdownMenuTrigger className="p-2 border rounded-sm hover:bg-zinc-200">
                                <EllipsisVertical className="w-4 h-4"/>  
                            </DropdownMenuTrigger>
                            <DropdownMenuContent>
                                <DropdownMenuLabel>Device {device.id}</DropdownMenuLabel>
                                <DropdownMenuSeparator></DropdownMenuSeparator>
                                <DropdownMenuItem>
                                    <Workflow className="w-4 h-4 me-2 "/>
                                    Connect
                                </DropdownMenuItem>
                                <DropdownMenuItem>
                                <Link to="/device/$deviceId" params={{deviceId: device.id}} className="inline-flex items-center grow">
                                    <ExternalLink className="w-4 h-4 me-4"/>
                                    Detail
                                </Link>
                                </DropdownMenuItem>
                                <DropdownMenuItem>
                                    <Trash2 className="w-4 h-4 me-2"/>
                                    Delete
                                   
                                    </DropdownMenuItem>
                            </DropdownMenuContent>
                        </DropdownMenu>
                        
                        
                    </td>
            </tr>
        </>
    )
}