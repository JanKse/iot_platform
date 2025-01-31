import React from "react";
import DeviceRow from "./deviceRow.tsx"

const devices = [
    { name: 'dev 1', description: 'dev 1 description', protocol:'mqtt', status:'online' },
    { name: 'dev 2', description: 'dev 2 description', protocol:'modbus', status:'offline' },
    { name: 'dev 3', description: 'dev 3 description', protocol:'mqtt', status:'online' },
  ];

export default function DeviceTable(){
    return(
        

        <div className="relative overflow-x-auto shadow-md sm:rounded-lg">
           
            <table className="w-full text-sm text-left rtl:text-right text-gray-500 dark:text-gray-400">
                <thead className="text-xs text-gray-700 uppercase bg-sky-50 dark:bg-gray-700 dark:text-gray-400">
                    <tr>
                       
                        <th scope="col" className="px-6 py-3">
                            Device name
                        </th>
                        <th scope="col" className="px-6 py-3">
                            Communication protocol
                        </th>
                        <th scope="col" className="px-6 py-3">
                            Status
                        </th>
                        <th scope="col" className="px-6 py-3">
                            Action
                        </th>
                        <th scope="col" className="px-6 py-3">
                            Edit settings
                        </th>
                    </tr>
                </thead>
                <tbody>
                    {devices.map(device=>
                        <DeviceRow device={device}/>
                    )}
                
                </tbody>
            </table>
        </div>

    )
}