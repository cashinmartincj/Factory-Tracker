import axios from 'axios'
//http://localhost:8000/backend/jigs_area/stats/studs_fitted?start_date=2025-07-22&end_date=2025-07-24

export interface assembly_output_entity
{
    ProjectID: string
    EndDate: Date,
    Unique_AssemblyRef: number,
    Total_Studs: number,
    Total_Screws: number,
    Delta_time_job: number,
    WorkerStatus: string,
    Uptime_log: number,
    Worker: number,
    Avg_Time_Process: number
}

export interface assembly_output
{
    assembly_output:assembly_output_entity[]
}

export const AssemblyOutput = async():Promise<assembly_output> => {
    try{
        const response = await axios.get<assembly_output>(`${import.meta.env.VITE_API_BASE_URL}/backend/jigs_area/stats/assembly_output`, {
            params: {
                start_date: "2025-07-22",
                end_date: "2025-08-24",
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