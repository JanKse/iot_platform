from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.events import EVENT_JOB_ERROR
import asyncio
import logging

logger = logging.getLogger(__name__)

class JobScheduler:
    
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        
    def init_scheduler(self):
        self.scheduler.add_listener(self.error_listiner, EVENT_JOB_ERROR)
        self.scheduler.start()


    def error_listiner(self, event):
        """Event listener pre job udalosti"""
        try:
            if hasattr(event, 'job_id'):
                 if event.code == EVENT_JOB_ERROR:
                    error_msg = str(event.exception)
                    self.scheduler.remove_job(event.job_id)
                    print(f'Job {event.job_id} raised {event.exception}')
        except Exception:
            pass  

        asyncio.create_task(self.notify_job_failure(event.job_id, error_msg))


       
    async def notify_job_failure(self, job_id: str, error: str):
        try:
            logger.error(f"Notifikácia: Job {job_id} zlyhal s chybou: {error}", exc_info=False)
        except Exception as e:
            logger.error(f"Chyba pri notifikácii: {str(e)}", exc_info=False)         
                    
               

    def add_job(self, func, trigger, args, id, seconds):
        return self.scheduler.add_job(func=func, args=args, id=id, seconds=seconds, trigger=trigger)

    def remove_job(self, job_id: str):
        self.scheduler.remove_job(job_id)

    def get_jobs(self):
        return self.scheduler.get_jobs()
    

    @property
    def running(self):
        return self.scheduler.running
    

    def shutdown(self):
        if not self.scheduler.running:
            return
        self.scheduler.shutdown()

