import { MetricCard } from "@/components/dashboard/MetricCard";
import { DateRangeFilter } from "@/components/dashboard/DateRangeFilter";
import { PolicyNotifications } from "@/components/dashboard/PolicyNotifications";
import PolicyAlertsFilters from "@/components/dashboard/PolicyAlertsFilters";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { PovertyHeatmap } from "@/components/map/PovertyHeatmap";
import { Badge } from "@/components/ui/badge";
import { Users, AlertCircle, MapPin, Calendar, Activity, TrendingUp } from "lucide-react";
import { useState, useEffect } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from "recharts";

import { createClient } from "@supabase/supabase-js";

// Initialize Supabase client
const supabaseUrl = import.meta.env.VITE_SUPABASE_URL;
const supabaseKey = import.meta.env.VITE_SUPABASE_ANON_KEY;

if (!supabaseUrl || !supabaseKey) {
  throw new Error("Supabase URL or Key is missing in .env");
}

const supabase = createClient(supabaseUrl, supabaseKey);

// Fetch metrics: total served, high risk, communities, events
async function fetchMetrics() {
  const { data, error } = await supabase
    .from("events")
    .select("id, total_served, zipcode, high_cholesterol, high_blood_pressure, high_a1c, high_lpa");

  if (error) {
    console.error("Error fetching metrics:", error);
    return null;
  }

  const totalServed = data.reduce((sum, row) => sum + (row.total_served || 0), 0);

  const highRiskFound = data.reduce((sum, row) => {
    const rowHighRisk =
      (row.high_cholesterol || 0) +
      (row.high_blood_pressure || 0) +
      (row.high_a1c || 0) +
      (row.high_lpa || 0);
    return sum + rowHighRisk;
  }, 0);

  const communitiesServed = new Set(data.map((row) => row.zipcode)).size;
  const eventsHosted = new Set(data.map((row) => row.id)).size;

  return { totalServed, highRiskFound, communitiesServed, eventsHosted };
}

// Fetch health concerns percentages based on totalServed
async function fetchHealthConcerns(totalServed: number) {
  const { data, error } = await supabase
    .from("events")
    .select("high_cholesterol, high_blood_pressure, high_a1c, high_lpa");

  if (error) {
    console.error("Error fetching health concerns:", error);
    return [];
  }

  const totals = data.reduce(
    (acc, row) => {
      acc.high_cholesterol += row.high_cholesterol || 0;
      acc.high_blood_pressure += row.high_blood_pressure || 0;
      acc.high_a1c += row.high_a1c || 0;
      acc.high_lpa += row.high_lpa || 0;
      return acc;
    },
    { high_cholesterol: 0, high_blood_pressure: 0, high_a1c: 0, high_lpa: 0 }
  );

  return [
    {
      name: "High Cholesterol",
      value: totals.high_cholesterol,
      percentage: totalServed ? ((totals.high_cholesterol / totalServed) * 100).toFixed(1) : 0,
      color: "hsl(var(--chart-1))",
    },
    {
      name: "High Blood Pressure",
      value: totals.high_blood_pressure,
      percentage: totalServed ? ((totals.high_blood_pressure / totalServed) * 100).toFixed(1) : 0,
      color: "hsl(var(--chart-2))",
    },
    {
      name: "Elevated A1C",
      value: totals.high_a1c,
      percentage: totalServed ? ((totals.high_a1c / totalServed) * 100).toFixed(1) : 0,
      color: "hsl(var(--chart-3))",
    },
    {
      name: "High LPA",
      value: totals.high_lpa,
      percentage: totalServed ? ((totals.high_lpa / totalServed) * 100).toFixed(1) : 0,
      color: "hsl(var(--chart-4))",
    },
  ];
}

// Fetch policy alerts with filters
async function fetchPolicyAlerts(filters: any) {
  let query = supabase.from("policy_alerts").select("*");

  // Apply type filter
  if (filters.type !== 'all') {
    query = query.eq('type', filters.type);
  }

  // Apply category filter
  if (filters.category !== 'all') {
    query = query.eq('category', filters.category);
  }

  // Apply handled status filter
  if (filters.handled !== 'all') {
    query = query.eq('handled', filters.handled === 'true');
  }

  // Apply deadline filter
  if (filters.hasDeadline !== 'all') {
    if (filters.hasDeadline === 'true') {
      query = query.not('deadline', 'is', null);
    } else {
      query = query.is('deadline', null);
    }
  }

  // Apply search term filter
  if (filters.searchTerm && filters.searchTerm.length > 0) {
    query = query.or(`title.ilike.%${filters.searchTerm}%,summary.ilike.%${filters.searchTerm}%`);
  }

  // Order by created_at descending
  query = query.order('created_at', { ascending: false });

  const { data, error } = await query;

  if (error) {
    console.error("Error fetching policy alerts:", error);
    return [];
  }

  return data || [];
}

const Overview = () => {
  const [dateRange, setDateRange] = useState("year");
  const [metrics, setMetrics] = useState<{
    totalServed: number;
    highRiskFound: number;
    communitiesServed: number;
    eventsHosted: number;
  } | null>(null);
  const [healthConcernsData, setHealthConcernsData] = useState<any[]>([]);

  const [policyAlerts, setPolicyAlerts] = useState<any[]>([]);
  const [policyFilters, setPolicyFilters] = useState({
    type: 'all',
    category: 'all',
    handled: 'all',
    hasDeadline: 'all',
    searchTerm: ''
  });

  useEffect(() => {
    const fetchData = async () => {
      const alerts = await fetchPolicyAlerts(policyFilters);
      setPolicyAlerts(alerts);
    };

    fetchData();
  }, [policyFilters]);

  useEffect(() => {
    const fetchData = async () => {
      const metricsData = await fetchMetrics();
      if (metricsData) {
        setMetrics(metricsData);
        const hcData = await fetchHealthConcerns(metricsData.totalServed);
        setHealthConcernsData(hcData);
      }
    };

    fetchData();
  }, []);

  const handleFilterChange = (newFilters: any) => {
  setPolicyFilters(newFilters);
};



  return (
    <div className="min-h-screen bg-background">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-start justify-between flex-wrap gap-4 mb-6">
            <div>
              <h2 className="text-3xl font-bold text-foreground mb-2">
                Year to Date Impact - 2025
              </h2>
              <p className="text-muted-foreground">
                Real-time tracking of our community health initiatives
              </p>
            </div>
            {/* Policy Alerts Filters and List */}
            
            <Card className="mb-8 shadow-lg">
              <PolicyAlertsFilters onFilterChange={handleFilterChange} />
        <CardHeader>
          <CardTitle className="text-xl font-bold">
            Policy Alerts ({policyAlerts.length})
          </CardTitle>
        </CardHeader>
        <CardContent>
          {policyAlerts.length === 0 ? (
            <p className="text-muted-foreground text-center py-8">
              No policy alerts match your filters
            </p>
          ) : (
            <div className="space-y-4">
              {policyAlerts.map((alert) => (
                <div 
                  key={alert.id} 
                  className="border rounded-lg p-4 hover:bg-accent/50 transition-colors"
                >
                  <div className="flex items-start justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <Badge 
                        variant={
                          alert.type === 'URGENT' 
                            ? 'destructive' 
                            : alert.type === 'MONITOR' 
                            ? 'default' 
                            : 'secondary'
                        }
                      >
                        {alert.type}
                      </Badge>
                      <Badge variant="outline">
                        {alert.category.replace(/_/g, ' ')}
                      </Badge>
                      {alert.handled && (
                        <Badge variant="outline" className="bg-green-50 text-green-700">
                          ✓ Handled
                        </Badge>
                      )}
                    </div>
                    {alert.deadline && (
                      <span className="text-sm text-muted-foreground">
                        Due: {new Date(alert.deadline).toLocaleDateString()}
                      </span>
                    )}
                  </div>
                  
                  <h3 className="font-semibold mb-2">{alert.title}</h3>
                  <p className="text-sm text-muted-foreground mb-2">
                    {alert.summary}
                  </p>
                  
                  {alert.impact && (
                    <div className="text-sm mb-2">
                      <span className="font-medium">Impact: </span>
                      {alert.impact}
                    </div>
                  )}
                  
                  {alert.actions && alert.actions.length > 0 && (
                    <div className="mt-3">
                      <p className="text-sm font-medium mb-1">Actions:</p>
                      <ul className="list-disc list-inside text-sm text-muted-foreground">
                        {alert.actions.map((action: any, idx: number) => (
                          <li key={idx}>{action.description || action}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                  
                  {alert.source_url && (
                    <a 
                      href={alert.source_url} 
                      target="_blank" 
                      rel="noopener noreferrer"
                      className="text-sm text-primary hover:underline mt-2 inline-block"
                    >
                      View Source →
                    </a>
                  )}
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

          </div>
        </div>

        {/* Key Metrics Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-2 gap-6 mb-8">
          <MetricCard
            title="Total Screened"
            value={metrics ? metrics.totalServed.toLocaleString() : "..."}
            icon={<Users className="h-5 w-5" />}
            variant="success"
          />
          <MetricCard
            title="High Risk Found"
            value={metrics ? metrics.highRiskFound.toLocaleString() : "..."}
            subtitle={
              metrics
                ? `${((metrics.highRiskFound / metrics.totalServed) * 100).toFixed(1)}% of total`
                : ""
            }
            icon={<AlertCircle className="h-5 w-5" />}
            variant="accent"
          />
          <MetricCard
            title="Communities Served"
            value={metrics ? metrics.communitiesServed : "..."}
            icon={<MapPin className="h-5 w-5" />}
          />
          <MetricCard
            title="Events Hosted"
            value={metrics ? metrics.eventsHosted : "..."}
            subtitle="Avg: 32 people"
            icon={<Calendar className="h-5 w-5" />}
          />
        </div>

        {/* Health Concerns Chart */}
        <Card className="mb-8 shadow-lg">
          <CardHeader>
            <CardTitle className="text-xl font-bold">Top Health Concerns Identified</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <ResponsiveContainer width="100%" height={300}>
                <BarChart data={healthConcernsData}>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.1} />
                  <XAxis dataKey="name" tick={{ fontSize: 12 }} angle={-45} textAnchor="end" height={100} />
                  <YAxis />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "hsl(var(--card))",
                      border: "1px solid hsl(var(--border))",
                      borderRadius: "8px",
                    }}
                  />
                  <Bar dataKey="value" fill="hsl(var(--primary))" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={healthConcernsData}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percentage }) => `${name}: ${percentage}%`}
                    outerRadius={100}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {healthConcernsData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "hsl(var(--card))",
                      border: "1px solid hsl(var(--border))",
                      borderRadius: "8px",
                    }}
                  />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="mt-6 space-y-3">
              {healthConcernsData.map((concern, index) => (
                <div key={index} className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <div className="w-4 h-4 rounded" style={{ backgroundColor: concern.color }} />
                    <span className="text-sm font-medium">{concern.name}</span>
                  </div>
                  <div className="flex items-center space-x-4">
                    <span className="text-sm text-muted-foreground">{concern.value} people</span>
                    <span className="text-sm font-semibold text-primary">{concern.percentage}%</span>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Geographic Reach */}
        <Card className="shadow-lg">
          <CardHeader>
            <CardTitle className="text-xl font-bold">Geographic Reach</CardTitle>
          </CardHeader>
          <CardContent>
            <PovertyHeatmap />
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

export default Overview;       
