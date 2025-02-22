
"use client"
 
import { zodResolver } from "@hookform/resolvers/zod"
import { useForm } from "react-hook-form"
import { useState } from "react";
import { z } from "zod";


import {
    Dialog,
    DialogContent,
    DialogDescription,
    DialogHeader,
    DialogTitle,
    DialogTrigger,
  } from "./ui/dialog"

  import {
    Select,
    SelectContent,
    SelectItem,
    SelectTrigger,
    SelectValue,
  } from "./ui/select"

import { Button } from "./ui/button"
import {
  Form,
  FormControl,
  FormDescription,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "./ui/form"
import { Input } from "./ui/input"
import { Checkbox } from "./ui/checkbox"


const deviceSchema = z.object({
    name: z.string().min(2, {
      message: "Username must be at least 2 characters.",
    }),
    description: z.string().min(2, {
        message: "Description must be at least 2 characters.",
      }),
    ip_adrress: z.string().ip({ version: "v4", 
        message: "Invalid Ip address or hostname" }),
    protocol: z.string().min(2, {
        message: "Invalid protocol",
      }),
    connect: z.boolean()

  })
   

export default function DeviceDialog(){

    const [open, setOpen] = useState(false);

    const form = useForm<z.infer<typeof deviceSchema>>({
        resolver: zodResolver(deviceSchema),
        defaultValues: {
            name: "",
            description: "",
            ip_adrress: "127.0.0.1",
            protocol: "modbus",
            connect: false
        },
    })



    function onSubmit(values: z.infer<typeof deviceSchema>) {
        // Do something with the form values.
        // ✅ This will be type-safe and validated.
        setOpen(false);
        console.log(values)
    }

    return(
        <Dialog open={open} onOpenChange={setOpen}>
            <DialogTrigger className="py-2 px-3 rounded-lg text-xs font-medium bg-zinc-900 text-zinc-50 hover:bg-zinc-800 shadow-sm hover:shadow transition-all duration-200">
                Add device
            </DialogTrigger>
            <DialogContent>
                <DialogHeader>
                    <DialogTitle>Create new device</DialogTitle>
                    <DialogDescription>
                    Add a new device to your system. Enter basic information such as device name, type and ip address and more. Once added, you can manage and monitor the device.
                    </DialogDescription>
                </DialogHeader>
                <Form {...form}>
                    <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-8">
                        <FormField
                        control={form.control}
                        name="name"
                        render={({ field }) => (
                            <FormItem>
                                <FormLabel>Device name</FormLabel>
                                <FormControl>
                                    <Input placeholder="name" {...field} />
                                </FormControl>
                                <FormDescription>
                                    This is public device name.
                                </FormDescription>
                                <FormMessage />
                            </FormItem>
                        )}
                        />
                        <FormField
                        control={form.control}
                        name="description"
                        render={({ field }) => (
                            <FormItem>
                                <FormLabel>Device Description</FormLabel>
                                <FormControl>
                                    <Input placeholder="description" {...field} />
                                </FormControl>
                                
                                <FormMessage />
                            </FormItem>
                        )}
                        />
                        <FormField
                        control={form.control}
                        name="ip_adrress"
                        render={({ field }) => (
                            <FormItem>
                                <FormLabel>Ip Address</FormLabel>
                                <FormControl>
                                    <Input placeholder="127.0.0.1" {...field} />
                                </FormControl>
                                
                                <FormMessage />
                            </FormItem>
                        )}
                        />
                        <FormField
                        control={form.control}
                        name="protocol"
                        render={({ field }) => (
                            <FormItem>
                                <FormLabel>Communication protocol</FormLabel>
                                <Select onValueChange={field.onChange} defaultValue="modbus">
                                    <FormControl>
                                    <SelectTrigger>
                                        <SelectValue placeholder="Select a verified email to display" />
                                    </SelectTrigger>
                                    </FormControl>
                                    <SelectContent>
                                    <SelectItem value="modbus">Modbus</SelectItem>
                                    <SelectItem value="mqtt">Mqtt</SelectItem>
                                    </SelectContent>
                                </Select>
                                <FormMessage />
                            </FormItem>
                        )}
                        />
                        <FormField
                        control={form.control}
                        name="connect"
                        render={({field}) => (
                            <FormItem >
                                 <div className="mb-2">
                                    <FormLabel className="text-base">Connect</FormLabel>
                                    <FormDescription>
                                    Connect after successfull create.
                                    </FormDescription>
                                </div>
                                <div className="flex flex-row items-start space-x-3 space-y-0">
                                <FormControl>
                                    <Checkbox onCheckedChange={field.onChange}/>
                                </FormControl>
                                <FormLabel className="text-sm font-normal">Auto Connect</FormLabel>
                                </div>
                                
                                <FormMessage />
                            </FormItem>
                        )}
                        />
                        <Button type="submit">Add device</Button>
                    </form>
                </Form>
            </DialogContent>
        </Dialog>
    )
}


