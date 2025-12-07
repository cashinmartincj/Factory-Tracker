import React, { useEffect, useRef } from "react";
import Plotly from "plotly.js-dist-min";

interface GaugeChartProps {
  value: number;
  title?: string;
  width?: number;
  height?: number;
}

const GaugeChart: React.FC<GaugeChartProps> = ({
  value,
  title,
  width = 400,
  height = 300,
}) => {
  const chartRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (chartRef.current) {
      const data: Partial<Plotly.PlotData>[] = [
        {
          type: "indicator",
          mode: "gauge+number",
          value,
          title: { text: title, font: { size: 20, color: "#fff" }},
          number: { font: { color: "white", size: 65 } },  // 👈 white value

          gauge: {
            axis: { range: [0, value], tickcolor: "white",  tickfont: { color: "white", size: 12 }},
            bar: { color: "#2D92F7" }, // Tailwind emerald-500
            borderwidth: 2,
            bordercolor: "#fff",
            bgcolor: "transparent",
          },
          domain: { x: [0, 1], y: [0, 1] },
        },
      ];

      const layout: Partial<Plotly.Layout> = {
        width,
        height,
        paper_bgcolor: "transparent",
        plot_bgcolor: "transparent",
        margin: { t: 60, b: 60, l: 60, r: 60 },
      };

      Plotly.newPlot(chartRef.current, data, layout, { displayModeBar: false });
    }
  }, [value, title, width, height]);

  return (
    <div className="w-full flex items-center justify-center p-2">
    <div className="w-4/5 bg-gray-900 rounded-2xl shadow-lg h-68 items-center ">
        <div ref={chartRef} />
    </div>
    </div>
  );
};

export default GaugeChart;
