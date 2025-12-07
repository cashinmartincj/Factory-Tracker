import { useEffect, useState } from "react";
import { AssemblyStatusLogs, type aggregate_status_logs } from "../Data/AssemblyStatusLogs";
import Plot from "react-plotly.js";
import { AggregateWorkersLog } from "../Data/AggregateWorkersLogs";
import { hashToColor, type PivotedData } from "./BarCharts";

export const RelativeWorkerAssStatus = ({chartKey, title, xaxis, yaxis}:{chartKey : string, title:string, xaxis:string, yaxis:string}) => {
  const [workerStatus, setWorkerStatus] = useState<string[]>([]);
  const [workers, setWorkers] = useState<string[]>([]);

  const [percentage, setPercentage] = useState<number[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(false);
  const [pivotData, setPivotData] = useState<PivotedData | null>(null);
  

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const response = await AggregateWorkersLog();
        const uniqueWorkers = Array.from(
          new Set(response.aggregate_workers_logs.map(x => x.Worker))
        ).sort();
        setWorkers(uniqueWorkers);
        const uniqueWorkerStatus = Array.from(
          new Set(response.aggregate_workers_logs.map(x => x.WorkerStatus))
        ).sort();
        setWorkerStatus(uniqueWorkerStatus);
        

        const pivot: PivotedData = {};
        for (const status of uniqueWorkerStatus) {
            pivot[status] = uniqueWorkers.map(worker_ => {
            const item = response.aggregate_workers_logs.find(
              x => x.WorkerStatus === status && x.Worker === worker_
            );
            return item ? (item as any)[chartKey] : null;
          });
        }
        setPivotData(pivot);
        console.log(uniqueWorkers,  uniqueWorkerStatus);
        console.log(pivot);

        if (workerStatus.length > 0 && percentage.length > 0) {
          setWorkerStatus(workerStatus);
          setPercentage(percentage);
        }

        setLoading(false);
      } catch (err) {
        setError(true);
        console.error("Failed to fetch data:", err);
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) return <div className="text-white">Loading...</div>;
  if (error) return <div className="text-red-500">Failed to load chart</div>;

  return (
    <div>
        <h1 className="font-mono text-sm text-white p-2 rounded flex justify-center items-center"> {title} </h1>
        <div className="w-full h-screen flex items-center justify-center bg-black text-white">
        {workers.length > 0 && workerStatus.length > 0 ? (
            <Plot
              data={Object.entries(pivotData ?? {}).map(([workerStatus, values]) => ({
                x: workers, // array of worker labels
                y: values as number[], // array of numbers
                name: workerStatus,
                type: "bar",
                marker: { color: hashToColor(workerStatus) },
              }))}
              layout={{
                autosize: true,
                barmode: "stack",
                paper_bgcolor: "black",
                plot_bgcolor: "black",
                font: { color: "white" },
                margin: { t: 30, r: 20, l: 60, b: 80 }, // more space for axis labels
                showlegend: true,
                legend: { orientation: "h", y: -0.2 },
                xaxis: {
                  title: { text: xaxis, font: { color: "white" } },
                  tickfont: { color: "white" },
                  linecolor: "white",
                  tickcolor: "white",
                  gridcolor: "gray",
                },
                yaxis: {
                  title: { text: yaxis, font: { color: "white" } },
                  tickfont: { color: "white" },
                  linecolor: "white",
                  tickcolor: "white",
                  gridcolor: "gray",
                },
              }}
              style={{ width: "100%", height: "100%" }}
              useResizeHandler
              config={{
                displaylogo: false,
                responsive: true,
              }}
            />
        ) : (
            <div className="text-gray-400">No data available</div>
        )}
        </div>
    </div>
  );
};
