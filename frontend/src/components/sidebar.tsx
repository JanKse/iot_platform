import {Link } from '@tanstack/react-router'
import { ReactNode } from 'react'
import { Home } from "lucide-react"


export default function SideBar(){


    function NavItem({href,icon: Icon, children}:{href:string,icon: any, children:ReactNode}){
        return (
            <Link to={href} className="flex items-center px-3 py-2 text-sm rounded-md transition-colors text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white hover:bg-gray-50 dark:hover:bg-[#1F1F23]">
                      <Icon className="h-4 w-4 mr-3 flex-shrink-0" />
                      {children}
                      
            </Link>
        )
    }


    return(
        <>

            <nav className='
                fixed inset-y-0 left-0 z-[70] w-64 bg-white dark:bg-[#0F0F12] 
                lg:static lg:w-64 border-r border-gray-200 dark:border-[#1F1F23]'>
            <div>
                <a href="">

                </a>
                <div className='h-full flex flex-col'>
                    <div className='flex-1 overflow-y-auto py-4 px-4'>
                        <div>
                            <div className='px-3 mb-2 text-xs font-semibold uppercase tracking-wider text-gray-500 dark:text-gray-400'>
                            Overview
                            </div>
                            <div className='space-y-1'>
                                <NavItem href='/' icon={Home}>
                                    Home
                                </NavItem>
                                <NavItem href='/about' icon={Home}>
                                    About
                                </NavItem>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            </nav>
             
        </>
    )
}