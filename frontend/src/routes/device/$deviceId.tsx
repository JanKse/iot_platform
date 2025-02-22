import { createFileRoute } from '@tanstack/react-router'
import ChartMeasurement from '../../components/chartmeasurement'



export const Route = createFileRoute('/device/$deviceId')({
  component: RouteComponent,
})

function RouteComponent() {
  return <div className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
              <div className="rounded-xl border bg-card text-card-foreground">
                <div className="p-6 flex flex-row items-center justify-between space-y-0 pb-2">
                    <div className="tracking-tight text-sm font-medium">
                        Device information
                    </div>
                </div>
                <div className="p-6 pt-0">
                  <div className="text-2xl font-bold">
                      aaa
                  </div> 
                  <p className="text-xs text-muted-foreground">Ds</p>
                </div>
              </div>
              <div className="rounded-xl border bg-card text-card-foreground">
                <div className="p-6 flex flex-row items-center justify-between space-y-0 pb-2">
                    <div className="tracking-tight text-sm font-medium">
                        Device information
                    </div>
                </div>
                <div className="p-6 pt-0">
                  <div className="text-2xl font-bold">
                      aaa
                  </div> 
                  <p className="text-xs text-muted-foreground">Ds</p>
                </div>
              </div>
              <div className="rounded-xl border bg-card text-card-foreground">
                <div className="p-6 flex flex-row items-center justify-between space-y-0 pb-2">
                    <div className="tracking-tight text-sm font-medium">
                        Device information
                    </div>
                </div>
                <div className="p-6 pt-0">
                  <div className="text-2xl font-bold">
                      aaa
                  </div> 
                  <p className="text-xs text-muted-foreground">Ds</p>
                </div>
              </div>
              <div className="rounded-xl border bg-card text-card-foreground">
                <div className="p-6 flex flex-row items-center justify-between space-y-0 pb-2">
                    <div className="tracking-tight text-sm font-medium">
                        Device information
                    </div>
                </div>
                <div className="p-6 pt-0">
                  <div className="text-2xl font-bold">
                      aaa
                  </div> 
                  <p className="text-xs text-muted-foreground">Ds</p>
                </div>
              </div>
            </div>
            
              <ChartMeasurement></ChartMeasurement>
          
         </div>
}
