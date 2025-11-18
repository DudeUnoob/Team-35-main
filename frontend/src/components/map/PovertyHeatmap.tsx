import { useEffect, useMemo, useRef, useState } from "react";
import eventsData from "@/data/events_rows.json";

type EventRow = {
  idx: number;
  id: number;
  date: string;
  city: string;
  state: string;
  zipcode: string;
  total_served: number;
  age_0_17: number;
  age_18_25: number;
  age_26_34: number;
  age_35_44: number;
  age_45_54: number;
  age_55_64: number;
  age_65_plus: number;
  female: number;
  male: number;
  insurance_medicaid: number;
  insurance_medicare: number;
  insurance_private: number;
  insurance_none: number;
  high_cholesterol: number;
  high_blood_pressure: number;
  high_a1c: number;
  high_lpa: number;
};

type EventSummary = {
  date: string;
  totalServed: number;
  highRisk: number;
  uninsured: number;
};

type AggregatedPoint = {
  zipcode: string;
  city: string;
  state: string;
  latitude: number;
  longitude: number;
  totalServed: number;
  highRisk: number;
  uninsured: number;
  female: number;
  male: number;
  events: EventSummary[];
  weight: number;
};

type HeatmapStatus = "loading" | "ready" | "error";

const ZIP_CENTROIDS: Record<string, { lat: number; lng: number }> = {
  "75023": { lat: 33.0545, lng: -96.7389 },
  "75038": { lat: 32.8857, lng: -96.9950 },
  "75201": { lat: 32.7876, lng: -96.7990 },
  "75215": { lat: 32.7393, lng: -96.7588 },
  "76102": { lat: 32.7555, lng: -97.3308 },
  "76106": { lat: 32.8126, lng: -97.3566 },
  "77002": { lat: 29.7569, lng: -95.3623 },
  "77020": { lat: 29.7736, lng: -95.3197 },
  "78202": { lat: 29.4290, lng: -98.4686 },
  "78207": { lat: 29.4248, lng: -98.5253 },
  "78401": { lat: 27.7947, lng: -97.3964 },
  "78701": { lat: 30.2693, lng: -97.7426 },
  "78721": { lat: 30.2702, lng: -97.6840 },
  "79401": { lat: 33.5856, lng: -101.8551 },
  "79901": { lat: 31.7587, lng: -106.4869 },
};

const MAP_CENTER = { lat: 37.0902, lng: -95.7129 };
const DEFAULT_RADIUS = 45;

const CUSTOM_GRADIENT = [
  "rgba(0, 255, 255, 0)",
  "rgba(0, 255, 255, 1)",
  "rgba(0, 191, 255, 1)",
  "rgba(0, 127, 255, 1)",
  "rgba(0, 63, 255, 1)",
  "rgba(0, 0, 255, 1)",
  "rgba(0, 0, 223, 1)",
  "rgba(0, 0, 191, 1)",
  "rgba(0, 0, 159, 1)",
  "rgba(0, 0, 127, 1)",
  "rgba(63, 0, 91, 1)",
  "rgba(127, 0, 63, 1)",
  "rgba(191, 0, 31, 1)",
  "rgba(255, 0, 0, 1)",
];

let googleMapsLoader: Promise<any> | null = null;

const loadGoogleMaps = (apiKey: string) => {
  if (typeof window === "undefined") {
    return Promise.reject(new Error("Google Maps can only load in a browser context"));
  }

  const existingGoogle = (window as any).google;
  if (existingGoogle?.maps?.visualization) {
    return Promise.resolve(existingGoogle);
  }

  if (!googleMapsLoader) {
    googleMapsLoader = new Promise((resolve, reject) => {
      const scriptId = "google-maps-sdk";
      const priorScript = document.getElementById(scriptId) as HTMLScriptElement | null;
      if (priorScript) {
        priorScript.addEventListener("load", () => resolve((window as any).google));
        priorScript.addEventListener("error", () => reject(new Error("Google Maps failed to load")));
        return;
      }

      const script = document.createElement("script");
      script.id = scriptId;
      script.src = `https://maps.googleapis.com/maps/api/js?key=${apiKey}&libraries=visualization`;
      script.async = true;
      script.defer = true;
      script.onload = () => resolve((window as any).google);
      script.onerror = () => reject(new Error("Google Maps failed to load"));
      document.head.appendChild(script);
    });
  }

  return googleMapsLoader;
};

const toAggregatedPoints = (rows: EventRow[]): AggregatedPoint[] => {
  const byZip = new Map<string, AggregatedPoint>();

  rows.forEach((row) => {
    const centroid = ZIP_CENTROIDS[row.zipcode];
    if (!centroid) {
      return;
    }

    const highRisk = row.high_cholesterol + row.high_blood_pressure + row.high_a1c + row.high_lpa;
    const uninsured = row.insurance_none;

    if (!byZip.has(row.zipcode)) {
      byZip.set(row.zipcode, {
        zipcode: row.zipcode,
        city: row.city,
        state: row.state,
        latitude: centroid.lat,
        longitude: centroid.lng,
        totalServed: 0,
        highRisk: 0,
        uninsured: 0,
        female: 0,
        male: 0,
        events: [],
        weight: 0,
      });
    }

    const entry = byZip.get(row.zipcode)!;
    entry.totalServed += row.total_served;
    entry.highRisk += highRisk;
    entry.uninsured += uninsured;
    entry.female += row.female;
    entry.male += row.male;
    entry.events.push({
      date: row.date,
      totalServed: row.total_served,
      highRisk,
      uninsured,
    });
  });

  const aggregated = Array.from(byZip.values()).map((point) => {
    point.events.sort((a, b) => (a.date < b.date ? 1 : -1));
    const severityScore = point.highRisk * 1.5 + point.uninsured * 0.6 + point.totalServed * 0.2;
    point.weight = Math.max(severityScore, 1);
    return point;
  });

  aggregated.sort((a, b) => b.weight - a.weight);
  return aggregated;
};

const formatDate = (value: string) => {
  try {
    return new Date(`${value}T00:00:00Z`).toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
    });
  } catch (error) {
    return value;
  }
};

const createTooltipHtml = (point: AggregatedPoint) => {
  const recentEvents = point.events.slice(0, 3);
  const eventsMarkup = recentEvents
    .map(
      (event) => `
        <li style="margin-bottom:6px;">
          <div style="font-weight:600;color:#1f2937;">${formatDate(event.date)}</div>
          <div style="font-size:12px;color:#4b5563;">Screened: ${event.totalServed.toLocaleString()} · High-risk: ${event.highRisk.toLocaleString()} · Uninsured: ${event.uninsured.toLocaleString()}</div>
        </li>
      `
    )
    .join("");

  return `
    <div style="min-width:220px; max-width:260px; font-family:'Inter',sans-serif; color:#1f2937;">
      <div style="border-bottom:1px solid #e5e7eb; margin-bottom:12px; padding-bottom:8px;">
        <div style="font-size:16px; font-weight:700;">${point.city}, ${point.state}</div>
        <div style="font-size:12px; color:#6b7280;">ZIP ${point.zipcode}</div>
      </div>
      <div style="display:flex; flex-direction:column; gap:6px; font-size:13px;">
        <div><span style="color:#6b7280;">Total screened:</span> <strong>${point.totalServed.toLocaleString()}</strong></div>
        <div><span style="color:#6b7280;">High-risk findings:</span> <strong>${point.highRisk.toLocaleString()}</strong></div>
        <div><span style="color:#6b7280;">Uninsured reached:</span> <strong>${point.uninsured.toLocaleString()}</strong></div>
        <div><span style="color:#6b7280;">Gender split:</span> <strong>${point.female.toLocaleString()}F / ${point.male.toLocaleString()}M</strong></div>
      </div>
      <div style="margin-top:12px; font-size:11px; letter-spacing:0.02em; color:#2563eb; text-transform:uppercase;">Recent events</div>
      <ul style="margin:8px 0 0; padding:0; list-style:none;">${eventsMarkup}</ul>
    </div>
  `;
};

export const PovertyHeatmap = () => {
  const mapRef = useRef<HTMLDivElement | null>(null);
  const mapInstanceRef = useRef<any>(null);
  const heatmapRef = useRef<any>(null);
  const markersRef = useRef<any[]>([]);
  const infoWindowRef = useRef<any | null>(null);

  const [status, setStatus] = useState<HeatmapStatus>("loading");
  const [error, setError] = useState<string | null>(null);
  const [selectedState, setSelectedState] = useState<string>("ALL");
  const [radius, setRadius] = useState<number>(DEFAULT_RADIUS);
  const [useGradient, setUseGradient] = useState<boolean>(true);

  const aggregatedPoints = useMemo<AggregatedPoint[]>(() => {
    return toAggregatedPoints(eventsData as EventRow[]);
  }, []);

  const stateOptions = useMemo(() => {
    const uniqueStates = Array.from(new Set(aggregatedPoints.map((point) => point.state))).sort();
    return ["ALL", ...uniqueStates];
  }, [aggregatedPoints]);

  const filteredPoints = useMemo(() => {
    if (selectedState === "ALL") {
      return aggregatedPoints;
    }
    return aggregatedPoints.filter((point) => point.state === selectedState);
  }, [aggregatedPoints, selectedState]);

  useEffect(() => {
    return () => {
      if (heatmapRef.current) {
        heatmapRef.current.setMap(null);
        heatmapRef.current = null;
      }
      markersRef.current.forEach((marker) => marker.setMap(null));
      markersRef.current = [];
    };
  }, []);

  useEffect(() => {
    let cancelled = false;

    const renderHeatmap = async () => {
      const apiKey = import.meta.env.VITE_GOOGLE_MAPS_API_KEY;
      if (!apiKey) {
        setError("Google Maps API key is not configured. Set VITE_GOOGLE_MAPS_API_KEY.");
        setStatus("error");
        return;
      }

      try {
        setStatus("loading");

        const googleMaps = await loadGoogleMaps(apiKey);
        if (cancelled) {
          return;
        }

        const pointsToRender = filteredPoints.length ? filteredPoints : aggregatedPoints;
        if (!pointsToRender.length) {
          setError("No outreach data available for the selected filters.");
          setStatus("error");
          if (heatmapRef.current) {
            heatmapRef.current.setMap(null);
          }
          markersRef.current.forEach((marker) => marker.setMap(null));
          markersRef.current = [];
          return;
        }

        if (!mapInstanceRef.current && mapRef.current) {
          mapInstanceRef.current = new googleMaps.maps.Map(mapRef.current, {
            center: MAP_CENTER,
            zoom: 4,
            mapTypeId: "roadmap",
            streetViewControl: false,
            mapTypeControl: false,
            fullscreenControl: false,
          });
        }

        const heatmapData = pointsToRender.map((point) => ({
          location: new googleMaps.maps.LatLng(point.latitude, point.longitude),
          weight: point.weight,
        }));

        const maxWeight = Math.max(...pointsToRender.map((point) => point.weight), 1);

        if (!heatmapRef.current) {
          heatmapRef.current = new googleMaps.maps.visualization.HeatmapLayer({
            data: heatmapData,
            dissipating: true,
            radius,
            opacity: 0.75,
            gradient: useGradient ? CUSTOM_GRADIENT : null,
            maxIntensity: maxWeight * 1.1,
          });
          heatmapRef.current.setMap(mapInstanceRef.current);
        } else {
          heatmapRef.current.setData(heatmapData);
          heatmapRef.current.set("radius", radius);
          heatmapRef.current.set("gradient", useGradient ? CUSTOM_GRADIENT : null);
          heatmapRef.current.set("maxIntensity", maxWeight * 1.1);
          if (!heatmapRef.current.getMap()) {
            heatmapRef.current.setMap(mapInstanceRef.current);
          }
        }

        if (mapInstanceRef.current) {
          if (selectedState === "ALL") {
            mapInstanceRef.current.setZoom(4);
            mapInstanceRef.current.panTo(MAP_CENTER);
          } else if (pointsToRender.length === 1) {
            mapInstanceRef.current.setCenter({
              lat: pointsToRender[0].latitude,
              lng: pointsToRender[0].longitude,
            });
            mapInstanceRef.current.setZoom(8);
          } else {
            const bounds = new googleMaps.maps.LatLngBounds();
            pointsToRender.forEach((point) =>
              bounds.extend(new googleMaps.maps.LatLng(point.latitude, point.longitude))
            );
            mapInstanceRef.current.fitBounds(bounds, { padding: 48 });
          }
        }

        markersRef.current.forEach((marker) => marker.setMap(null));
        markersRef.current = [];

        const infoWindow = infoWindowRef.current ?? new googleMaps.maps.InfoWindow();
        infoWindowRef.current = infoWindow;

        pointsToRender.forEach((point) => {
          const marker = new googleMaps.maps.Marker({
            position: { lat: point.latitude, lng: point.longitude },
            map: mapInstanceRef.current,
            title: `${point.city}, ${point.state}`,
            icon: {
              path: googleMaps.maps.SymbolPath.CIRCLE,
              scale: Math.min(12 + (point.weight / maxWeight) * 12, 26),
              fillColor: "#2563eb",
              fillOpacity: 0.9,
              strokeColor: "#ffffff",
              strokeWeight: 2,
            },
          });

          marker.addListener("click", () => {
            infoWindow.setContent(createTooltipHtml(point));
            infoWindow.open({ anchor: marker, map: mapInstanceRef.current });
          });

          markersRef.current.push(marker);
        });

        setError(null);
        setStatus("ready");
      } catch (err) {
        if (cancelled) {
          return;
        }
        const message = err instanceof Error ? err.message : "Failed to render heatmap.";
        setError(message);
        setStatus("error");
      }
    };

    renderHeatmap();

    return () => {
      cancelled = true;
    };
  }, [aggregatedPoints, filteredPoints, radius, selectedState, useGradient]);

  return (
    <div className="relative h-[420px] w-full overflow-hidden rounded-lg border border-border">
      <div ref={mapRef} className="absolute inset-0" />

      <div className="pointer-events-auto absolute left-4 top-4 z-10 max-w-xs rounded-lg bg-background/90 p-4 shadow-lg backdrop-blur">
        <h3 className="text-base font-semibold text-foreground">U.S. Poverty Heatmap</h3>
        <p className="mt-1 text-xs text-muted-foreground">
          Higher intensity shows communities with elevated risk indicators from recent BHA events.
        </p>

        <div className="mt-3 space-y-3 text-sm">
          <label className="flex flex-col gap-1">
            <span className="font-medium text-muted-foreground">Focus State</span>
            <select
              id="poverty-state-filter"
              value={selectedState}
              onChange={(event) => setSelectedState(event.target.value)}
              className="h-9 rounded-md border border-input bg-background px-2 text-sm shadow-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
            >
              {stateOptions.map((state) => (
                <option key={state} value={state}>
                  {state === "ALL" ? "All States" : state}
                </option>
              ))}
            </select>
          </label>

          <label className="flex flex-col gap-1">
            <span className="font-medium text-muted-foreground">Heatmap Radius</span>
            <input
              type="range"
              min={10}
              max={80}
              value={radius}
              onChange={(event) => setRadius(Number(event.target.value))}
              className="accent-primary"
            />
            <span className="text-xs text-muted-foreground">{radius}px</span>
          </label>

          <label className="flex items-center gap-2 text-sm text-muted-foreground">
            <input
              type="checkbox"
              checked={useGradient}
              onChange={(event) => setUseGradient(event.target.checked)}
              className="h-4 w-4 rounded border border-input"
            />
            Use high-contrast gradient
          </label>

          <p className="text-[11px] text-muted-foreground/80">
            Data source: BHA outreach events (<code className="font-mono">events_rows.json</code>)
          </p>
        </div>
      </div>

      {status === "loading" && (
        <div className="absolute inset-0 flex items-center justify-center bg-background/80 text-sm text-muted-foreground">
          Loading poverty heatmap...
        </div>
      )}
      {status === "error" && error && (
        <div className="absolute inset-0 flex flex-col items-center justify-center space-y-2 bg-background/80 p-6 text-center text-sm text-destructive">
          <p>{error}</p>
          <p className="text-muted-foreground">Verify Google Maps API access and event coordinates.</p>
        </div>
      )}
    </div>
  );
};
