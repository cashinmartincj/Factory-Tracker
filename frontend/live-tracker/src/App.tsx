import { useEffect, useRef, useState } from "react";
import "./App.css";
import "./index.css";
import { Jigs } from "./Components/Jigs";
import { AssemblyJigSummary } from "./Components/AssemblyJigSummary";
import { AggStatusLogChart } from "./Components/AggStatusLogChart";
import { WorkerLogSummary } from "./Components/WorkerLogSummary";

function App() {
  const [isOpen, setIsOpen] = useState(false);
  const navRef = useRef<HTMLDivElement>(null);

  // Close sidebar if clicked outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (navRef.current && !navRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };

    if (isOpen) {
      document.addEventListener("mousedown", handleClickOutside);
    } else {
      document.removeEventListener("mousedown", handleClickOutside);
    }

    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, [isOpen]);

  return (
    <div className="flex h-screen bg-gray-100 text-black">
      {/* Sidebar */}
      <div
        ref={navRef}
        className={`fixed top-0 left-0 h-full bg-white shadow-lg transition-all duration-300 ease-in-out ${
          isOpen ? "w-48" : "w-12"
        }`}
      >
        {/* Burger button */}
        <button
          className="m-2 p-2 rounded hover:bg-gray-200 focus:outline-none text-black"
          onClick={() => setIsOpen((prev) => !prev)}
        >
          ☰
        </button>

        {/* Expanded content */}
        {isOpen && (
          <div className="mt-4 flex flex-col space-y-2 px-2">
            <button className="w-full text-left px-3 py-2 rounded hover:bg-gray-200">
              Dashboard
            </button>
            <button className="w-full text-left px-3 py-2 rounded hover:bg-gray-200">
              Schedule
            </button>
          </div>
        )}
      </div>

      {/* Main content */}
      <div
        className={`flex-1 transition-all duration-300 ${
          isOpen ? "ml-48" : "ml-12"
        } p-4`}
      >
        <Jigs />
        <AssemblyJigSummary />
        <AggStatusLogChart />
        <WorkerLogSummary />
      </div>
    </div>
  );
}

export default App;
