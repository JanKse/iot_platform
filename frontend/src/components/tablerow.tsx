import { Device } from "../types"
import { Microchip } from "lucide-react"

export default function TableRow({device}: {device:Device}){
    return (
        <>
            <tr className="rounded-lg hover:bg-zinc-100 dark:hover:bg-zinc-800/50 transition-all duration-200">
                    <td className="px-6 p-4 flex items-center gap-2">
                        <div><Microchip className="w-3.5 h-3.5 text-zinc-900 dark:text-zinc-50"/></div>
                        <span>{device.id}</span>
                        
                    </td>
                    
                    <td className="px-6 py-4">
                        {device.description}
                    </td>
                    <td className="px-6 py-4">
                        {device.protocol}
                    </td>
                    <td className="px-6 py-4">
                        {device.status}
                    </td>
                    <td className="px-6 py-4">
                        <a href="#" className="font-medium text-blue-600 dark:text-blue-500 hover:underline">Edit</a>
                    </td>
            </tr>
        </>
    )
}