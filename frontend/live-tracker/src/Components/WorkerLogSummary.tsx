import StackedBarChart from "./BarCharts";
import { RelativeWorkerAssStatus } from "./RelativeWorkerAssStatus";

export const WorkerLogSummary = () => {

    const plotList = {
        "TotalWorkTime" : {"Title" : "Worker Job Sheet", "X-label" :  "Worker", "Y-label" : "Time [Hrs]"} ,
        "Delta_t_log" : {"Title": "Absolute Worker Assembly Status", "X-label" :  "Worker", "Y-label" : "Time [Hrs]"},
        "WorkStatusPercentage" : {"Title": "Relative Worker Assembly Status", "X-label" :  "Worker", "Y-label" : "Percentage [%]"}
        };

  return (
        <div className="w-full min-h-screen flex flex-col items-start justify-start bg-black text-white p-4">
        <div className="w-full grid grid-cols-3 gap-x-2 gap-y-6 overflow-auto">
            {Object.entries(plotList).map(([key, value]) => (
            <RelativeWorkerAssStatus key={key} title={value["Title"]} xaxis={value["X-label"]} yaxis={value["Y-label"]} chartKey={key} />
            ))}
        </div>
        </div>

  );
};
