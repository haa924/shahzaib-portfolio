import React, { useState, useEffect } from "react";
import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  LineElement,
  PointElement,
  CategoryScale,
  LinearScale,
} from "chart.js";

import "./App.css";

ChartJS.register(LineElement, PointElement, CategoryScale, LinearScale);

function App() {
  const rainfallOptions = [0, 10, 20, 30, 40, 50, 60];
  const riverLevelOptions = [0, 1, 2, 3, 4, 5, 6];
  const humidityOptions = [30, 40, 50, 60, 70, 80, 90];
  const soilMoistureOptions = [10, 20, 30, 40, 50];

  const [rainfall, setRainfall] = useState(0);
  const [riverLevel, setRiverLevel] = useState(0);
  const [humidity, setHumidity] = useState(30);
  const [soilMoisture, setSoilMoisture] = useState(10);
  const [risk, setRisk] = useState(null);
  const [loading, setLoading] = useState(false);

  // ---------------- LIVE GRAPH DATA ----------------
  const [graphData, setGraphData] = useState({
    labels: ["1", "2", "3", "4", "5"],
    datasets: [
      {
        label: "River Level (m)",
        data: [1, 2, 1.5, 3, 2],
        borderColor: "white",
        borderWidth: 3,
        tension: 0.4,
      },
    ],
  });

  // REAL-TIME GRAPH UPDATE EVERY 2 SECONDS
  useEffect(() => {
    const interval = setInterval(() => {
      setGraphData((prev) => {
        const newData = [...prev.datasets[0].data];
        newData.shift();
        newData.push(Math.random() * 5 + 1);

        return {
          ...prev,
          datasets: [{ ...prev.datasets[0], data: newData }],
        };
      });
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  // ---------------- PREDICTION ----------------
  const handlePredict = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const res = await fetch("http://127.0.0.1:5000/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          rainfall,
          river_level: riverLevel,
          humidity,
          soil_moisture: soilMoisture,
        }),
      });

      const data = await res.json();
      setRisk(data.risk);
    } catch (err) {
      alert("Backend not connected!");
    }

    setLoading(false);
  };

  return (
    <div className="main">

      {/* HEADER */}
      <div className="header">
        <h1>🌧️ Flood Forecast Intelligence</h1>
        <p>AI-Driven Real-Time Prediction Dashboard</p>
      </div>

      {/* MAIN CARDS */}
      <div className="content">

        {/* INPUT CARD */}
        <div className="hero-card">
          <h2>Input Weather Parameters</h2>

          <form onSubmit={handlePredict} className="form-card">
            <div className="row">
              <div className="field">
                <label>Rainfall (mm)</label>
                <select onChange={(e) => setRainfall(e.target.value)}>
                  {rainfallOptions.map((v) => (
                    <option key={v}>{v}</option>
                  ))}
                </select>
              </div>

              <div className="field">
                <label>River Level (m)</label>
                <select onChange={(e) => setRiverLevel(e.target.value)}>
                  {riverLevelOptions.map((v) => (
                    <option key={v}>{v}</option>
                  ))}
                </select>
              </div>
            </div>

            <div className="row">
              <div className="field">
                <label>Humidity (%)</label>
                <select onChange={(e) => setHumidity(e.target.value)}>
                  {humidityOptions.map((v) => (
                    <option key={v}>{v}</option>
                  ))}
                </select>
              </div>

              <div className="field">
                <label>Soil Moisture (%)</label>
                <select onChange={(e) => setSoilMoisture(e.target.value)}>
                  {soilMoistureOptions.map((v) => (
                    <option key={v}>{v}</option>
                  ))}
                </select>
              </div>
            </div>

            <button type="submit" className="predict-btn">
              {loading ? "Predicting..." : "Predict Flood Risk"}
            </button>
          </form>

          {risk !== null && (
            <div className={`result-card ${risk === 1 ? "high" : "low"}`}>
              <h2>
                Flood Risk:{" "}
                <span>{risk === 1 ? "HIGH ⚠️" : "LOW ✅"}</span>
              </h2>

              {risk === 1 && (
                <div className="pulse-alert">⚠️ HIGH RISK ALERT ⚠️</div>
              )}
            </div>
          )}
        </div>

        {/* GRAPH CARD */}
        <div className="graph-card">
          <h2>📊 Live River Level Graph</h2>
          <div className="graph-box">
            <Line data={graphData} />
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
