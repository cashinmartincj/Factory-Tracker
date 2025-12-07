import StackedBarChart from "./BarCharts";
import LineChart from "./LineChart";

export const AssemblyJigSummary = () => {

    const BarChartList = {
        "Total_Screws" : {"Title" : "Screws Fitted", "X-axis":"Date", "Y-axis":"Screws"}, 
        "Total_Studs" : {"Title" : "Studs Fitted", "X-axis":"Date", "Y-axis":"Studs"}, 
        "Unique_AssemblyRef" : {"Title" : "Frames Built", "X-axis":"Date", "Y-axis":"Frames"},
        "Delta_time_job" : {"Title" : "Frame Assembly Duration", "X-axis":"Date", "Y-axis":"Time [mins]"},
        "Worker": {"Title" : "Assembly Worker",  "X-axis":"Date", "Y-axis":"Count"},
        };
    const LineChartList = {
        "Avg_Time_Process":{"Title" : "Average Process Time", "X-axis":"Date", "Y-axis":"Effeciency [min/(frame * worker)]"}
    }
    

  return (
        <div className="w-full min-h-screen flex flex-col items-start justify-start bg-black text-white p-4">
        <div className="w-full grid grid-cols-3 gap-x-2 gap-y-6 overflow-auto">
            {Object.entries(BarChartList).map(([key, value]) => (
            <StackedBarChart key={key} title={value["Title"]} xaxis={value["X-axis"]} yaxis={value["Y-axis"]}chartKey={key} />
            ))}
            {
            Object.entries(LineChartList).map(([key, value]) => (
                <LineChart key={key} title={value["Title"]} xaxis={value["X-axis"]} yaxis={value["Y-axis"]}chartKey={key} />
            ))
            }
        </div>
        </div>

  );
};
