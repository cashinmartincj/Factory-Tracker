import axios from 'axios'
//http://localhost:8000/backend/jigs_area/stats/studs_fitted?start_date=2025-07-22&end_date=2025-07-24

interface worker_status
{
    Worker: string,
    WorkerStatus: string,
    Delta_t_log: number,
    TotalWorkTime: number,
    WorkStatusPercentage: number
}
interface aggregate_workers_logs
{
    aggregate_workers_logs: worker_status[]
}
export const AggregateWorkersLog = async():Promise<aggregate_workers_logs> => {
    try{
        const response = await axios.get<aggregate_workers_logs>(`${import.meta.env.VITE_API_BASE_URL}/backend/jigs_area/stats/aggregate_workers_logs`, {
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