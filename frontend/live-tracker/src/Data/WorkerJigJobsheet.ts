import axios from 'axios'
//http://localhost:8000/backend/jigs_area/stats/studs_fitted?start_date=2025-07-22&end_date=2025-07-24

export interface worker_jigs_jobsheet
{
    Name: string,
    WorkDescription: string,
    WorkTime: number
}

export interface worker_jigs_Jobsheet_list
{
    worker_jigs_jobsheet:worker_jigs_jobsheet[]
}
export const WorkerJigJobsheet = async():Promise<worker_jigs_Jobsheet_list> => {
    try{
        const response = await axios.get<worker_jigs_Jobsheet_list>(`${import.meta.env.VITE_API_BASE_URL}/backend/jigs_area/stats/worker_jigs_jobsheet`, {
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
        console.error('Error fetching worker jig jobsheet:', error);
        throw new Error('Failed to fetch worker jig jobsheet.');
    }
}