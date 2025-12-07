import axios from 'axios'
//http://localhost:8000/backend/jigs_area/stats/studs_fitted?start_date=2025-07-22&end_date=2025-07-24

export interface assembled_frames
{
    assembled_frames:number
}

export const AssembledFrames = async():Promise<assembled_frames> => {
    try{
        const response = await axios.get<assembled_frames>(`${import.meta.env.VITE_API_BASE_URL}/backend/jigs_area/stats/assembled_frames`, {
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