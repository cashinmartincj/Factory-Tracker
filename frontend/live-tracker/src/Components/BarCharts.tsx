import Plot from "react-plotly.js";
import type { assembly_output } from "../Data/AssemblyOutput";
import { useEffect, useState } from "react";
import { AssemblyOutput } from "../Data/AssemblyOutput";

export type PivotedData = Record<string, (number | null)[]>;

// --- stable color generator ---
export function hashString(str: string): number 
{ 
  let hash = 0; for (let i = 0; i < str.length; i++) 
    { 
      hash = str.charCodeAt(i) + ((hash << 1721) - hash); 
      hash = hash & hash; // keep 32-bit 
    } 
  return Math.abs(hash); 
}

export function hashToColor(str: string): string {
  const hash = hashString(str);
  const hue = hash % 373;
  return `hsl(${hue}, 65%, 50%)`;
}

export default function StackedBarChart({
  chartKey,
  title,
  xaxis,
  yaxis

}: {
  chartKey: string;
  title: string;
  xaxis:string;
  yaxis:string;
}) {
  const [assemblyOutputs, setAssemblyOutputs] = useState<assembly_output | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<boolean>(false);
  const [endDates, setEndDates] = useState<Date[]>([]);
  const [projects, setProjects] = useState<string[]>([]);
  const [pivotData, setPivotData] = useState<PivotedData | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);
        const response = await AssemblyOutput();
        setAssemblyOutputs(response);

        const uniqueEndDates = Array.from(
          new Set(response.assembly_output.map((x) => x.EndDate))
        ).sort();
        setEndDates(uniqueEndDates);

        const projectIDs = Array.from(
          new Set(response.assembly_output.map((x) => x.ProjectID))
        );
        setProjects(projectIDs);

        const pivot: PivotedData = {};
        for (const project of projectIDs) {
          pivot[project] = uniqueEndDates.map((date) => {
            const item = response.assembly_output.find(
              (x) => x.ProjectID === project && x.EndDate === date
            );
            return item ? (item as any)[chartKey] : null;
          });
        }
        setPivotData(pivot);
        setLoading(false);
      } catch (err) {
        setError(true);
        console.error("Failed to fetch jobsheet:", err);
        setLoading(false);
      }
    };

    fetchData();
  }, [chartKey]);

  if (loading) {
    return <div className="text-white">Loading...</div>;
  }

  if (error) {
    return <div className="text-red-500">Error loading data</div>;
  }

  return (
    <div className="flex flex-col items-center justify-center w-full h-full bg-black text-white">
      <h1 className="font-mono text-sm text-white p-2 rounded">{title}</h1>

      <div className="w-full max-w-[900px] h-[60vh] p-4">
        {pivotData && (
          <>
            <Plot
              data={Object.entries(pivotData).map(([projectID, values]) => ({
                x: endDates,
                y: values,
                name: projectID,
                type: "bar",
                marker: { color: hashToColor(projectID) },
              }))}
              layout={{
                autosize: true,
                barmode: "stack",
                paper_bgcolor: "black",
                plot_bgcolor: "black",
                font: { color: "white" },
                margin: { t: 30, r: 20, l: 50, b: 60 },
                xaxis: {
                  title: { text: xaxis, font: { color: "white" } },
                  tickfont: { color: "white" },
                  linecolor: "white",
                  gridcolor: "gray", // ✅ grid lines visible
                  zeroline: false,
                },
                yaxis: {
                  title: { text: yaxis, font: { color: "white" } },
                  tickfont: { color: "white" },
                  linecolor: "white",
                  gridcolor: "gray", // ✅ grid lines visible
                  zeroline: false,
                },
              }}
              style={{ width: "100%", height: "100%" }}
              useResizeHandler
              config={{
                displaylogo: false,
                responsive: true,
                displayModeBar: true,
                modeBarButtonsToRemove: ["sendDataToCloud"],
              }}
            />
          </>
          
        )}
      </div>
    </div>
  );
}
