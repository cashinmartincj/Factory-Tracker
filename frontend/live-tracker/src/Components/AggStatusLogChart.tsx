import { useEffect, useState } from "react";
import { AssemblyStatusLogs, type aggregate_status_logs } from "../Data/AssemblyStatusLogs";
import Plot from "react-plotly.js";

export const AggStatusLogChart = () => {
  const [workerStatus, setWorkerStatus] = useState<string[]>([]);
  const [percentage, setPercentage] = useState<number[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(false);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const response = await AssemblyStatusLogs();

        const workerStatus = response.aggregate_status_logs.map(
          (x: aggregate_status_logs) => x.WorkerStatus
        );
        const percentage = response.aggregate_status_logs.map(
          (x: aggregate_status_logs) => x.Percentage
        );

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
    <div className="w-full h-screen flex items-center justify-center bg-black text-white">
      {percentage.length > 0 && workerStatus.length > 0 ? (
        <Plot
          data={[
            {
              values: percentage,
              labels: workerStatus,
              type: "pie",
              textinfo: "label+percent",
              hole: 0.4,
              textposition: "outside", // ✅ labels outside slices
              automargin: true,        // ✅ prevents clipping
            },
          ]}
          layout={{
            autosize: true,
            paper_bgcolor: "black",
            plot_bgcolor: "black",
            font: { color: "white" },
            margin: { t: 60, r: 60, l: 60, b: 60 },
            showlegend: true,
            legend: { orientation: "h", y: -0.2 },
          }}
          style={{ width: "100%", height: "100%" }} // ✅ nicely centered & scaled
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
  );
};
