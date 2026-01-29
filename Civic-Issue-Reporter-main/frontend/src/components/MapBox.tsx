import React, { useEffect, useRef } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

import markerIcon from "leaflet/dist/images/marker-icon.png";
import markerShadow from "leaflet/dist/images/marker-shadow.png";

const DefaultIcon = L.icon({
  iconUrl: markerIcon,
  shadowUrl: markerShadow,
});
L.Marker.prototype.options.icon = DefaultIcon;

interface MapComponentProps {
  onLocationSelect: (lat: number, lng: number, address: string) => void;
}

const MapBox: React.FC<MapComponentProps> = ({ onLocationSelect }) => {
  const mapRef = useRef<L.Map | null>(null);
  const markerRef = useRef<L.Marker | null>(null);
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    // Init map
    mapRef.current = L.map(containerRef.current, {
      center: [20.932185, 77.757218],
      zoom: 12,
    });

    // Tile layer
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "© OpenStreetMap contributors",
    }).addTo(mapRef.current);

    // Cursor styling
    mapRef.current.on("mouseover", () => {
      mapRef.current!.getContainer().style.cursor = "crosshair";
    });

    mapRef.current.on("mouseout", () => {
      mapRef.current!.getContainer().style.cursor = "";
    });

    return () => {
      mapRef.current?.remove();
      mapRef.current = null;
      markerRef.current = null;
    };
  }, []);

  // FREE Reverse Geocoding
  async function reverseGeocode(lat: number, lng: number) {
    try {
      const resp = await fetch(
        `https://nominatim.openstreetmap.org/reverse?lat=${lat}&lon=${lng}&format=json`
      );
      const data = await resp.json();
      return data.display_name || `${lat}, ${lng}`;
    } catch {
      return `${lat}, ${lng}`;
    }
  }

  // 🟢 Get user location when button is clicked
  const handleUseMyLocation = () => {
    if (!navigator.geolocation) {
      alert("Geolocation is not supported by your browser.");
      return;
    }

    navigator.geolocation.getCurrentPosition(
      async (pos) => {
        const lat = pos.coords.latitude;
        const lng = pos.coords.longitude;

        // Move map to current location
        mapRef.current!.setView([lat, lng], 15);

        // Set or move marker
        if (!markerRef.current) {
          markerRef.current = L.marker([lat, lng], { draggable: true }).addTo(
            mapRef.current!
          );
        } else {
          markerRef.current.setLatLng([lat, lng]);
        }

        // Reverse geocode
        const address = await reverseGeocode(lat, lng);

        // Pass coordinates to parent
        onLocationSelect(lat, lng, address);
      },
      () => {
        alert("Unable to retrieve your location.");
      }
    );
  };

  return (
    <div style={{ width: "100%", height: "100%", position: "relative" }}>
      {/* 🟢 “Use My Location” button */}
      <button
        onClick={handleUseMyLocation}
        style={{
          position: "absolute",
          zIndex: 1000,
          top: "10px",
          right: "10px",
          background: "#2563eb",
          color: "white",
          padding: "10px 14px",
          borderRadius: "8px",
          border: "none",
          cursor: "pointer",
          fontWeight: "600",
          boxShadow: "0 2px 6px rgba(0,0,0,0.2)",
        }}
      >
        📍 Use My Location
      </button>

      {/* Map container */}
      <div
        ref={containerRef}
        style={{ width: "100%", height: "100%" }}
      />
    </div>
  );
};

export default MapBox;
