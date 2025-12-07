import { useEffect, useState } from "react";
import { StudsFitted } from "../Data/StudsFitted";
import GaugeChart from "./Gauges";
import { AssembledFrames } from "../Data/AssembledFrames";
import { Projects } from "../Data/Projects";
import { ScrewsFitted } from "../Data/ScrewsFitted";

export const Jigs = () => {
  const GaugeTitle = [
    "Frame built",
    "Studs Fitted",
    "Screws Fitted",
    "Projects",
    "Projects",
    "Projects",
  ];

  const [GaugeValue, setGaugeValue] = useState<number[]>([-1, -1, -1, -1, -1, -1]);
  const [Loading, setLoading] = useState<boolean>(false);
  const [Error, setError] = useState<boolean>(false);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);

        // fetch all at once
        const [assembled, studs, screws, projects] = await Promise.all([
          AssembledFrames(),
          StudsFitted(),
          ScrewsFitted(),
          Projects(),
        ]);

        const newValues = [
          assembled.assembled_frames,
          studs.studs_fitted,
          screws.screws_fitted,
          projects.projects,
          projects.projects, // copy
          projects.projects, // copy
        ];

        setGaugeValue(newValues);
        setLoading(false);
      } catch (err) {
        setError(true);
        console.error("Failed to fetch jobsheet:", err);
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (Error) {
    return (
      <div className="flex items-center justify-center w-full h-screen bg-black text-red-500">
        Failed to load data.
      </div>
    );
  }

  return (
    <>
      {Loading ? (
        <div className="flex items-center justify-center w-full h-screen bg-black text-white">
          Loading...
        </div>
      ) : (
        <div className="w-full h-screen grid grid-cols-3 gap-x-2 gap-y-6 p-4 bg-black text-white justify-center overflow-hidden">
          {GaugeTitle.map((title, index) => (
            <GaugeChart
              key={index}
              value={GaugeValue?.[index] ?? 0}
              title={title}
            />
          ))}
        </div>
      )}
    </>
  );
};
