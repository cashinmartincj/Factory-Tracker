import axios from 'axios'
//http://localhost:8000/backend/jigs_area/stats/studs_fitted?start_date=2025-07-22&end_date=2025-07-24

export interface aggregate_status_logs
{
    WorkerStatus: string,
    Delta_t_log: number,
    Percentage: number

}

export interface aggregate_status
{
    aggregate_status_logs: aggregate_status_logs[];
    // projects:aggregate_status_logs[]
}

export const AssemblyStatusLogs = async():Promise<aggregate_status> => {
    try{
        const response = await axios.get<aggregate_status>(`${import.meta.env.VITE_API_BASE_URL}/backend/jigs_area/stats/aggregate_status_logs`, {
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