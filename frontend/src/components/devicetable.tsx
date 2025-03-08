import TableRow from "./tablerow"
import { Device } from "../types"


export default function DeviceTalbe(){

   

    const devices: Device[] = [
        {id: "1", description: "ahoj", status: "online", protocol:"modbus"},
        {id: "1", description: "ahoj", status: "online", protocol:"modbus"},
        {id: "1", description: "ahoj", status: "online", protocol:"modbus"}
    ]

    return (
        <>
            <div className="flex-1">
                <div className="w-full bg-white dark:bg-zinc-900/70 border border-zinc-100 dark:border-zinc-800 rounded-xl shadow-sm backdrop-blur-xl h-full">
                    <div className="p-4 border-b border-zinc-100 dark:border-zinc-800">
                        <p className="text-xs text-zinc-600 dark:text-zinc-400">Total Active Device</p>
                        <h1 className="text-2xl font-semibold text-zinc-900 dark:text-zinc-50">5</h1>
                    </div>
                    <div className="p-3">
                        <div className="flex items-center justify-between mb-2">
                            <h2 className="text-xs font-medium text-zinc-900 dark:text-zinc-100">Your Devices</h2>
                        </div>
                        <div className="space-y-1">
                            <table className="w-full text-sm text-left rounded-xl border border-gray-200 " >
                                <thead>
                                    <tr>
                                        <th scope="col" className="p-4">Device</th>
                                        <th scope="col" className="p-4">Description</th>
                                        <th scope="col" className="p-4">Protocol</th>
                                        <th scope="col" className="p-4">Status</th>
                                        <th scope="col" className="p-4">Action</th>
                                    </tr>
                                </thead>
                                <tbody className="rounded-lg">
                                {devices.map((device, key) =>
                                    <TableRow key={key} device={device}></TableRow>
                                )}
                                </tbody>
                            </table>
                        </div>
                    </div>
                    <div className="p-2 border-t border-zinc-100 dark:border-zinc-800">
                        <div className="grid grid-cols-4 gap-2">
                            <button className="flex items-center justify-center gap-2 py-2 px-3 rounded-lg text-xs font-medium bg-zinc-900 dark:bg-zinc-50 text-zinc-50 dark:text-zinc-900 hover:bg-zinc-800 dark:hover:bg-zinc-200 shadow-sm hover:shadow transition-all duration-200">Add</button>
                            <button className="flex items-center justify-center gap-2 py-2 px-3 rounded-lg text-xs font-medium bg-zinc-900 dark:bg-zinc-50 text-zinc-50 dark:text-zinc-900 hover:bg-zinc-800 dark:hover:bg-zinc-200 shadow-sm hover:shadow transition-all duration-200">Add</button>
                            <button className="flex items-center justify-center gap-2 py-2 px-3 rounded-lg text-xs font-medium bg-zinc-900 dark:bg-zinc-50 text-zinc-50 dark:text-zinc-900 hover:bg-zinc-800 dark:hover:bg-zinc-200 shadow-sm hover:shadow transition-all duration-200">Add</button>
                            <button className="flex items-center justify-center gap-2 py-2 px-3 rounded-lg text-xs font-medium bg-zinc-900 dark:bg-zinc-50 text-zinc-50 dark:text-zinc-900 hover:bg-zinc-800 dark:hover:bg-zinc-200 shadow-sm hover:shadow transition-all duration-200">Add</button>

                        </div>
                    </div>
                </div>
            </div>
        </>
    )
}