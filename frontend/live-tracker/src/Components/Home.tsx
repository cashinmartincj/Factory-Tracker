import { useEffect, useState } from "react";
import { WorkerJigJobsheet, type worker_jigs_Jobsheet_list } from "../Data/WorkerJigJobsheet";

export const Home = () => {
  const [jigJobSheet, setJigJobSheet] = useState<worker_jigs_Jobsheet_list | null>(null);
  const [jigJobSheetloading, setJigJobSheetloading] = useState<boolean>(false);
  const [jigJobSheetError, setJigJobSheetError] = useState<boolean>(false);

  useEffect(() => {
    const fetchData = async () => {
      try {
        if (jigJobSheet === null) {
          setJigJobSheetloading(true);
          const response = await WorkerJigJobsheet();
          console.log(response);
          setJigJobSheet(response);
        }
        setJigJobSheetloading(false);
      } catch (error) {
        setJigJobSheetError(true);
        console.error("Failed to fetch jobsheet:", error);
      }
    };

    fetchData();
  }, [jigJobSheet]);

  return (
    <div className="w-full h-screen flex items-center justify-center bg-black text-white">
      <div className="w-4/5 bg-gray-900 rounded-2xl shadow-lg overflow-hidden">
      {!jigJobSheetloading && <>
      <table className="min-w-full border-collapse">
          <thead>
            <tr className="bg-gray-800 text-gray-200">
              <th className="px-6 py-3 text-left text-sm font-semibold">Song</th>
              <th className="px-6 py-3 text-left text-sm font-semibold">Artist</th>
              <th className="px-6 py-3 text-left text-sm font-semibold">Year</th>
            </tr>
          </thead>
          <tbody>
            {
              jigJobSheet?.worker_jigs_jobsheet.map((job, index) => (
                <tr
                  key={index}
                  className="odd:bg-gray-900 even:bg-gray-800 hover:bg-gray-700 transition-colors"
                >
                  <td className="px-6 py-4 text-sm">{job.Name}</td>
                  <td className="px-6 py-4 text-sm">{job.WorkDescription}</td>
                  <td className="px-6 py-4 text-sm">{job.WorkTime}</td>
                </tr>
              ))}
          </tbody>
        </table>
      </>}
        
      </div>
    </div>
  );
};
