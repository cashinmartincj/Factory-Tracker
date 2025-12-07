import axios from 'axios'
//http://localhost:8000/backend/jigs_area/stats/studs_fitted?start_date=2025-07-22&end_date=2025-07-24

export interface studs_fitted
{
    studs_fitted:number
}

export const StudsFitted = async():Promise<studs_fitted> => {
    try{
        const response = await axios.get<studs_fitted>(`${import.meta.env.VITE_API_BASE_URL}/backend/jigs_area/stats/studs_fitted`, {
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