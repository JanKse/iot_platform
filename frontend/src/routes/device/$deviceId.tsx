import { createFileRoute } from '@tanstack/react-router'
import ChartMeasurement from '../../components/chartmeasurement'
import { deviceService } from "../../services/deviceService"
import { queryOptions } from '@tanstack/react-query'
import { queryClient } from '../../main'
import { useQuery } from '@tanstack/react-query'
import { useParams } from '@tanstack/react-router'
import { getStatusString } from "../../utils"

const deviceQueryOptions = (deviceId: string) => {
  return queryOptions({
    queryKey: ['device', deviceId],
    queryFn: () => deviceService.getDeviceById(deviceId),
})

}



export const Route = createFileRoute('/device/$deviceId')({
  loader: ({ params }) =>  queryClient.ensureQueryData(deviceQueryOptions(params.deviceId)),
  component: RouteComponent
  
})

function RouteComponent() {

  const { deviceId } = useParams({ from: '/device/$deviceId' });

  const { data: device, isLoading, error } = useQuery(deviceQueryOptions(deviceId));
  
  if (isLoading) return <div>Načítavam...</div>;
  if (error) return <div>Chyba: {error.message}</div>;

 

  return <div className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
              <div className="rounded-xl border bg-card text-card-foreground">
                <div className="p-6 flex flex-row items-center justify-between space-y-0 pb-2">
                    <div className="tracking-tight text-md font-bold">
                        Device information
                    </div>
                </div>
                <div className="p-6 pt-0">
                  <div className="text-sm font-medium">
                      {device.id}
                  </div>
                  <p className="text-sm text-muted-foreground">{device.description}</p>
                </div>
              </div>
              <div className="rounded-xl border bg-card text-card-foreground">
                <div className="p-6 flex flex-row items-center justify-between space-y-0 pb-2">
                    <div className="tracking-tight text-md font-bold">
                        Network information
                    </div>
                </div>
                <div className="p-6 pt-0">
                  <div className="text-sm">
                    <div className="grid grid-cols-2">
                      <span className="font-bold">Protocol: </span><span className="justify-self-end">{device.protocol_type}</span>
                    </div>
                    <div className="grid grid-cols-2">
                    <span className="font-bold">IP Address: </span><span className="justify-self-end">{

                    (device.connection_params.host === undefined)
                    ? device.connection_params.broker
                    : device.connection_params.host
                    
                    }</span>
                    </div>
                    <div className="grid grid-cols-2">
                    <span className="font-bold">Port: </span><span className="justify-self-end">{device.connection_params.port}</span>
                    </div>
                  </div> 
                </div>
              </div>
              <div className="rounded-xl border bg-card text-card-foreground">
                <div className="p-6 flex flex-row items-center justify-between space-y-0 pb-2">
                    <div className="tracking-tight text-md font-bold">
                        Device status
                    </div>
                </div>
                <div className="p-6 pt-0">
                  <div className="text-2xl font-bold">
                      {getStatusString(device.status)}
                  </div> 
                 
                </div>
              </div>
              <div className="rounded-xl border bg-card text-card-foreground">
                <div className="p-6 flex flex-row items-center justify-between space-y-0 pb-2">
                    <div className="tracking-tight text-sm font-medium">
                        Settings & Commands
                    </div>
                </div>
                <div className="p-6 pt-0">
                  
                </div>
              </div>
            </div>
            
              <ChartMeasurement></ChartMeasurement>
          
         </div>
}
