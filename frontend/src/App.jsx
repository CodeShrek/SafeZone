import { useEffect, useRef, useState } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

const API_URL = "http://localhost:5000";
const SIMULATION = false;

function App() {
  const mapRef = useRef(null); 
  const [userPos, setUserPos] = useState(null);
  const [targetPos, setTargetPos] = useState(null);
  const [safetyData, setSafetyData] = useState([]);
  const [mode, setMode] = useState("view");

  useEffect(() => {
    if (mapRef.current) return; 

    const map = L.map("map").setView([28.629, 77.209], 14);

    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "© OpenStreetMap"
    }).addTo(map);

    mapRef.current = map;

    map.on("click", (e) => {
      if (mode === "report") {
        setTargetPos(e.latlng);
        L.marker([e.latlng.lat, e.latlng.lng]).addTo(map);
      }
    });

    loadSafetyData();
  }, [mode]);

  const loadSafetyData = async () => {
    let data = [];

    if (SIMULATION) {
      data = [
        { lat: 28.635, lng: 77.22, severity: "High", description: "Harassment reported" },
        { lat: 28.61, lng: 77.23, severity: "Medium", description: "Low lighting" }
      ];
    } else {
      const response = await fetch(`${API_URL}/get-safety-data`);
      const result = await response.json();
      data = result.data;
    }

    setSafetyData(data);
  };
-
  useEffect(() => {
    if (!mapRef.current || !safetyData.length) return;

    safetyData.forEach((item) => {
      const color =
        item.severity === "High" ? "red" :
        item.severity === "Medium" ? "orange" :
        "green";

      L.circle([item.lat, item.lng], {
        radius: 120,
        color,
        fillColor: color,
        fillOpacity: 0.4
      })
        .addTo(mapRef.current)
        .bindPopup(`<b>${item.severity} Risk</b><br>${item.description}`);
    });
  }, [safetyData]);

  const getUserLocation = () => {
    setUserPos({ lat: 28.629, lng: 77.209 });
  };

  const submitReview = async () => {
    const visit_date = document.getElementById("visit-date").value;
    const review_text = document.getElementById("review-text").value;

    if (!targetPos) {
      alert("Click on the map to choose a location.");
      return;
    }

    const body = {
      target_location: targetPos,
      review_text,
      visit_date
    };

    const response = await fetch(`${API_URL}/submit-review`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body)
    });

    const result = await response.json();
    alert(result.message);
  };

  return (
    <div className="flex h-screen overflow-hidden">
      <div className="w-[350px] bg-white shadow-xl flex flex-col">
        <div className="bg-black text-white p-3">
          <h4 className="m-0">🛡️ SafeZone</h4>
        </div>

        <div className="flex border-b">
          <button
            className={`flex-1 p-2 ${mode === "view" ? "bg-gray-200" : ""}`}
            onClick={() => setMode("view")}
          >
             View Safety
          </button>
          <button
            className={`flex-1 p-2 ${mode === "report" ? "bg-gray-200" : ""}`}
            onClick={() => setMode("report")}
          >
             Report
          </button>
        </div>

        {mode === "view" && (
          <div className="p-4">
            <h5>Current Area Status</h5>
            <p className="text-sm text-gray-500">Based on verified reports.</p>

            {!safetyData.length ? (
              <p>Loading data...</p>
            ) : (
              safetyData.map((item, idx) => (
                <div
                  key={idx}
                  className={`p-2 my-2 border-l-4 ${
                    item.severity === "High"
                      ? "border-red-500"
                      : item.severity === "Medium"
                      ? "border-yellow-500"
                      : "border-green-500"
                  }`}
                >
                  <h6 className="font-semibold">{item.severity} Risk</h6>
                  <p>{item.description}</p>
                  <small className="text-gray-500">{item.date}</small>
                </div>
              ))
            )}
          </div>
        )}

        {mode === "report" && (
          <div className="p-4">
            <div className="bg-blue-100 p-2 text-xs rounded">
              <b>Step 1:</b> Click map to choose location<br />
              <b>Step 2:</b> Verify GPS then submit
            </div>

            <button
              className="mt-3 p-2 border w-full"
              onClick={getUserLocation}
            >
               Check My GPS
            </button>

            <p className="text-sm text-gray-600 mt-2">
              GPS: {userPos ? "Active ✓" : "Not Connected"}
            </p>

            {userPos && (
              <div>
                <label>Date of Visit</label>
                <input type="date" id="visit-date" className="border p-1 w-full" />

                <label className="mt-2">Details</label>
                <textarea
                  id="review-text"
                  className="border p-1 w-full"
                  rows="3"
                ></textarea>

                <button
                  onClick={submitReview}
                  className="w-full mt-3 p-2 bg-red-600 text-white"
                >
                  Submit Report
                </button>
              </div>
            )}
          </div>
        )}
      </div>

      <div
        id="map"
        className="flex-grow"
        style={{ height: "100vh", width: "100%" }}
      ></div>
    </div>
  );
}

export default App;
