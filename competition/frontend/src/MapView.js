import React, { useEffect, useState } from "react";
import { MapContainer, TileLayer, GeoJSON, Marker, Popup } from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import "./MapView.css";

// Use your uploaded image as a custom marker icon.
// Provided local path (will be transformed to URL by the environment):
const logoUrl = "/mnt/data/A_user_interface_screenshot_displays_a_flood_forec.png";

const sensorIcon = new L.Icon({
  iconUrl: logoUrl,
  iconSize: [36, 36],
  iconAnchor: [18, 36],
  popupAnchor: [0, -36],
});

export default function MapView() {
  const [zones, setZones] = useState(null);

  useEffect(() => {
    fetch("http://127.0.0.1:5000/zones")
      .then((r) => r.json())
      .then((geojson) => setZones(geojson))
      .catch((err) => console.error("Zones fetch error:", err));
  }, []);

  // style function for polygons based on risk level
  const zoneStyle = (feature) => {
    const level = feature.properties?.level || "low";
    if (level === "high") return { color: "#ff4d4d", weight: 2, fillOpacity: 0.45 };
    if (level === "medium") return { color: "#ffad33", weight: 2, fillOpacity: 0.35 };
    return { color: "#4dd17a", weight: 2, fillOpacity: 0.25 };
  };

  // center map to (lon, lat) of your scene; change to your coords
  const center = [31.522, 72.805]; // [lat, lon]

  return (
    <div className="map-wrapper">
      <MapContainer center={center} zoom={13} style={{ height: "100%", minHeight: 450, borderRadius: 12 }}>
        <TileLayer
          attribution='&copy; OpenStreetMap contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        {zones && zones.features && zones.features.map((f, idx) => {
          if (f.geometry.type === "Polygon" || f.geometry.type === "MultiPolygon") {
            return <GeoJSON key={idx} data={f} style={zoneStyle} />;
          }
          if (f.geometry.type === "Point") {
            const [lon, lat] = f.geometry.coordinates;
            return (
              <Marker key={idx} position={[lat, lon]} icon={sensorIcon}>
                <Popup>
                  <strong>{f.properties.name}</strong><br/>
                  {f.properties.type === "sensor" && <>Water level: {f.properties.water_level} m</>}
                </Popup>
              </Marker>
            );
          }
          return null;
        })}
      </MapContainer>
    </div>
  );
}
