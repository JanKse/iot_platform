import { createFileRoute } from '@tanstack/react-router'
import { Microchip } from "lucide-react"
import DeviceTable from '../components/devicetable'





export const Route = createFileRoute('/')({
  component: Index,
})

function Index() {



  return (
    <div className="space-y-4">
      <div className="bg-white dark:bg-[#0F0F12] rounded-xl p-6 flex flex-col border border-gray-200 dark:border-[#1F1F23]">
        <h2 className="text-lg font-bold text-gray-900 dark:text-white mb-4 text-left flex items-center gap-2">

          Devices
          <Microchip className="w-3.5 h-3.5 text-zinc-900 dark:text-zinc-50"/>
        </h2>
       
          <DeviceTable></DeviceTable>
       
        
      </div>
    </div>
  )
}