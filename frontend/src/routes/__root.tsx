import { createRootRoute, Outlet } from '@tanstack/react-router'
import { TanStackRouterDevtools } from '@tanstack/router-devtools'
import SideBar from '../components/sidebar'
import TopNav from '../components/topnav'

export const Route = createRootRoute({


  
  component: () => (
    <>
      <div className='flex h-screen'>
        <SideBar></SideBar>
        <div className="w-full flex flex-1 flex-col">
          <TopNav></TopNav>
          <main className='flex-1 overflow-auto p-6 bg-white dark:bg-[#0F0F12]'>
            <Outlet />
          </main>
        </div>
      </div>
      <TanStackRouterDevtools />
    </>
  ),
})