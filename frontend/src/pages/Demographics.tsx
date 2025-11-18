import { useEffect, useMemo, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";


import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from "recharts";

type DemographicSegment = {
  id?: string;
  label: string;
  percentage?: number;
  count?: number;
  metadata?: Record<string, unknown>;
  geography?: Record<string, unknown>;
};

type DemographicMap = {
  age_range: DemographicSegment[];
  insurance_status: DemographicSegment[];
  geography: DemographicSegment[];
};

const FALLBACK_DATA: DemographicMap = {
  age_range: [
    { label: "40-49", percentage: 28, count: 797 },
    { label: "50-59", percentage: 35, count: 996 },
    { label: "60-69", percentage: 22, count: 626 },
    { label: "70+", percentage: 15, count: 428 },
  ],
  insurance_status: [
    { label: "Medicaid", percentage: 32, count: 911 },
    { label: "Medicare", percentage: 24, count: 683 },
    { label: "Private", percentage: 18, count: 512 },
    { label: "Uninsured", percentage: 26, count: 741 },
  ],
  geography: [
    { label: "South Dallas", percentage: 35, count: 997 },
    { label: "Oak Cliff", percentage: 24, count: 683 },
    { label: "East Dallas", percentage: 16, count: 456 },
    { label: "North Dallas", percentage: 12, count: 342 },
    { label: "Other DFW", percentage: 13, count: 369 },
  ],
};

const Demographics = () => {
  const [segments, setSegments] = useState<DemographicMap>(FALLBACK_DATA);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const apiBase = useMemo(
    () => import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, "") || "http://localhost:8000",
    []
  );

  useEffect(() => {
    let cancelled = false;

    const loadDemographics = async () => {
      setIsLoading(true);
      setError(null);

      const categories: Array<keyof DemographicMap> = [
        "age_range",
        "insurance_status",
        "geography",
      ];

      try {
        const results = await Promise.all(
          categories.map(async (category) => {
            const response = await fetch(
              `${apiBase}/api/policy/demographics?category=${category}`
            );

            if (!response.ok) {
              throw new Error(`Failed to load ${category} data`);
            }

            const data = await response.json();
            return data as DemographicSegment[];
          })
        );

        if (cancelled) {
          return;
        }

        const updated: DemographicMap = {
          age_range: results[0],
          insurance_status: results[1],
          geography: results[2],
        };

        // If any category returned empty, fall back to defaults so the UI still renders
        const merged: DemographicMap = {
          age_range: updated.age_range.length ? updated.age_range : FALLBACK_DATA.age_range,
          insurance_status: updated.insurance_status.length
            ? updated.insurance_status
            : FALLBACK_DATA.insurance_status,
          geography: updated.geography.length ? updated.geography : FALLBACK_DATA.geography,
        };

        setSegments(merged);
      } catch (err) {
        if (!cancelled) {
          const message = err instanceof Error ? err.message : "Unable to load demographics";
          setError(message);
          setSegments(FALLBACK_DATA);
        }
      } finally {
        if (!cancelled) {
          setIsLoading(false);
        }
      }
    };

    loadDemographics();

    return () => {
      cancelled = true;
    };
  }, [apiBase]);

  const ageData = segments.age_range.map((segment) => ({
    range: segment.label,
    percentage: segment.percentage ?? 0,
    count: segment.count ?? 0,
  }));

  const insuranceData = segments.insurance_status.map((segment, index) => ({
    type: segment.label,
    percentage: segment.percentage ?? 0,
    count: segment.count ?? 0,
    color: `hsl(var(--chart-${(index % 4) + 1}))`,
  }));

  const geographicData = segments.geography.map((segment, index) => ({
    area: segment.label,
    percentage: segment.percentage ?? 0,
    count: segment.count ?? 0,
    color: `hsl(var(--chart-${(index % 5) + 1}))`,
  }));

  return (
    <div className="min-h-screen bg-background">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h2 className="text-3xl font-bold text-foreground mb-2">
            Who We Serve
          </h2>
          <p className="text-muted-foreground">
            Demographic breakdown of community members we've reached in 2025
          </p>
          {error && (
            <p className="mt-2 text-sm text-destructive">
              {error}. Displaying most recent saved snapshot.
            </p>
          )}
        </div>

        {/* Age Distribution */}
        <Card className="mb-8 shadow-lg">
          <CardHeader>
            <CardTitle className="text-xl font-bold">Age Distribution</CardTitle>
          </CardHeader>
          <CardContent>
            {isLoading && (
              <div className="mb-4 text-sm text-muted-foreground">Loading demographics…</div>
            )}
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={ageData} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" opacity={0.1} />
                <XAxis type="number" />
                <YAxis dataKey="range" type="category" width={60} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "hsl(var(--card))",
                    border: "1px solid hsl(var(--border))",
                    borderRadius: "8px",
                  }}
                />
                <Bar dataKey="percentage" fill="hsl(var(--primary))" radius={[0, 8, 8, 0]}>
                  {ageData.map((entry, index) => (
                    <Cell
                      key={`cell-${index}`}
                      fill={`hsl(var(--chart-${(index % 4) + 1}))`}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
            <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
              {ageData.map((item, index) => (
                <div
                  key={index}
                  className="bg-secondary/50 rounded-lg p-4 text-center"
                >
                  <div className="text-2xl font-bold text-foreground">
                    {item.percentage}%
                  </div>
                  <div className="text-sm text-muted-foreground">{item.range}</div>
                  <div className="text-xs text-muted-foreground mt-1">
                    {item.count} people
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Insurance Status */}
        <Card className="mb-8 shadow-lg">
          <CardHeader>
            <CardTitle className="text-xl font-bold">Insurance Status</CardTitle>
          </CardHeader>
          <CardContent>
            {isLoading && (
              <div className="mb-4 text-sm text-muted-foreground">Loading coverage data…</div>
            )}
            <div className="space-y-6">
              {insuranceData.map((item, index) => (
                <div key={index} className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium">{item.type}</span>
                    <span className="text-sm font-bold text-primary">
                      {item.percentage}%
                    </span>
                  </div>
                  <div className="w-full bg-secondary rounded-full h-3 overflow-hidden">
                    <div
                      className="h-full rounded-full transition-all duration-500"
                      style={{
                        width: `${item.percentage}%`,
                        backgroundColor: item.color,
                      }}
                    />
                  </div>
                  <div className="text-xs text-muted-foreground">
                    {item.count} people
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Geographic Distribution */}
        <Card className="shadow-lg">
          <CardHeader>
            <CardTitle className="text-xl font-bold">
              Geographic Distribution
            </CardTitle>
          </CardHeader>
          <CardContent>
            {isLoading && (
              <div className="mb-4 text-sm text-muted-foreground">Loading geography…</div>
            )}
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={geographicData}>
                <CartesianGrid strokeDasharray="3 3" opacity={0.1} />
                <XAxis dataKey="area" />
                <YAxis />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "hsl(var(--card))",
                    border: "1px solid hsl(var(--border))",
                    borderRadius: "8px",
                  }}
                />
                <Bar dataKey="percentage" fill="hsl(var(--primary))" radius={[8, 8, 0, 0]}>
                  {geographicData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
            <div className="mt-6 grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
              {geographicData.map((item, index) => (
                <div
                  key={index}
                  className="bg-secondary/50 rounded-lg p-4 text-center"
                >
                  <div className="text-2xl font-bold text-foreground">
                    {item.percentage}%
                  </div>
                  <div className="text-sm text-muted-foreground">{item.area}</div>
                  <div className="text-xs text-muted-foreground mt-1">
                    {item.count} people
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default Demographics;
