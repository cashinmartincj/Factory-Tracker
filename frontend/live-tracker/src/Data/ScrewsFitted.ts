import axios from 'axios'
//http://localhost:8000/backend/jigs_area/stats/studs_fitted?start_date=2025-07-22&end_date=2025-07-24

export interface screws_fitted

{
    screws_fitted:number
}

export const ScrewsFitted = async():Promise<screws_fitted> => {
    try{
        const response = await axios.get<screws_fitted>(`${import.meta.env.VITE_API_BASE_URL}/backend/jigs_area/stats/screws_fitted`, {
            params: {
                start_date: "2025-07-22",
                end_date: "2025-07-24",
            }
        });
        console.log(response.data);
        return response.data;
    }
    catch (error) 
    {
        console.error('Error fetching Studs Fitted Count:', error);
        throw new Error('Failed to fetch Studs Fitted Count.');
    }
}