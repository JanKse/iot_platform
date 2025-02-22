import api from "../api/axios";

export const deviceService = {

    getDevices:  async () => {
        return api.get('/devices', )
          .then(function(response){
            return response.data
          })
          .catch(error => {
            console.error('Error fetching devices:', error);
            throw error; // Preposielame chybu ďalej, aby ju spracoval TanStack Query
          });
    },

    getDeviceById: async (dev_id: string) => {
        
        return api.get(`/device/${dev_id}`).then(
             response => response.data
        ).catch(error => {
            console.error('Error fetching device:', error);
            throw error; // Preposielame chybu ďalej, aby ju spracoval TanStack Query
          });
        
        
        
    }

    
    


}