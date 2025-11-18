import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { Brain, TrendingUp, MapPin, AlertTriangle, Users, Activity, AlertCircle } from "lucide-react";
import { useState, useEffect, useCallback } from "react";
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
import { Progress } from "@/components/ui/progress";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

interface Recommendation {
  zipcode: string;
  city: string;
  state: string;
  priority_score: number;
  priority_level: string;
  predicted_risk_rate: number;
  predicted_attendance: number;
  predicted_high_risk_count: number;
  reasons: string[];
  last_visit: string | null;
  poverty_rate: number;
}

interface ModelStats {
  model_trained: boolean;
  training_events: number;
  unique_zipcodes: number;
  avg_risk_rate: number;
  avg_attendance: number;
  model_version: string;
  algorithm: string;
}

interface DemographicInsights {
  overall_stats: {
    avg_risk_rate: number;
    avg_attendance: number;
    total_events: number;
  };
  risk_by_state: Record<string, number>;
  insurance_impact: {
    avg_risk_with_low_coverage: number;
    avg_risk_with_high_coverage: number;
  };
  top_risk_zipcodes: Array<{
    zipcode: string;
    city: string;
    state: string;
    risk_rate: number;
  }>;
}

type StepStatus = "pending" | "in_progress" | "completed" | "error";

interface TrainingStep {
  id: string;
  label: string;
  status: StepStatus;
}

interface TrainingStatus {
  status: "idle" | "in_progress" | "completed" | "error";
  current_step: string | null;
  progress: number;
  steps: TrainingStep[];
  last_error?: string | null;
  started_at?: string | null;
  completed_at?: string | null;
  model_trained: boolean;
}

const MLInsights = () => {
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [modelStats, setModelStats] = useState<ModelStats | null>(null);
  const [insights, setInsights] = useState<DemographicInsights | null>(null);
  const [trainingStatus, setTrainingStatus] = useState<TrainingStatus | null>(null);
  const [stateFilter, setStateFilter] = useState<string>("all");
  const [loading, setLoading] = useState(true);
  const [retraining, setRetraining] = useState(false);
  const [apiError, setApiError] = useState<string | null>(null);

  const fetchTrainingStatus = useCallback(async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/ml/training-status`);
      if (!response.ok) {
        throw new Error(`Status: ${response.status}`);
      }
      const data: TrainingStatus = await response.json();
      setTrainingStatus(data);
      setApiError(null);
      return data;
    } catch (error) {
      console.error("Error fetching training status:", error);
      setTrainingStatus(null);
      setApiError(
        `Unable to reach the ML API at ${API_BASE_URL}. Ensure the backend server is running and accessible.`,
      );
      return null;
    }
  }, []);

  const fetchMLData = useCallback(async () => {
    setLoading(true);
    try {
      const recUrl = stateFilter === "all"
        ? `${API_BASE_URL}/api/ml/recommendations?limit=20`
        : `${API_BASE_URL}/api/ml/recommendations?state=${stateFilter}&limit=20`;
      const recResponse = await fetch(recUrl);
      const recData = await recResponse.json();
      setRecommendations(recData.recommendations || []);

      const statsResponse = await fetch(`${API_BASE_URL}/api/ml/model-stats`);
      const statsData = await statsResponse.json();
      setModelStats(statsData);

      const insightsResponse = await fetch(`${API_BASE_URL}/api/ml/insights`);
      const insightsData = await insightsResponse.json();
      setInsights(insightsData);
      setApiError(null);
    } catch (error) {
      console.error("Error fetching ML data:", error);
      setApiError(
        `Unable to reach the ML API at ${API_BASE_URL}. Ensure the backend server is running and accessible.`,
      );
    } finally {
      setLoading(false);
    }
  }, [stateFilter]);

  useEffect(() => {
    fetchMLData();
  }, [fetchMLData]);

  useEffect(() => {
    fetchTrainingStatus();
  }, [fetchTrainingStatus]);

  useEffect(() => {
    if (trainingStatus?.status === "in_progress") {
      const interval = setInterval(() => {
        fetchTrainingStatus();
      }, 1000);

      return () => clearInterval(interval);
    }

    return undefined;
  }, [trainingStatus?.status, fetchTrainingStatus]);

  useEffect(() => {
    if (!trainingStatus) {
      return;
    }

    if (trainingStatus.status === "in_progress") {
      setRetraining(true);
      return;
    }

    if (trainingStatus.status === "completed") {
      if (retraining) {
        fetchMLData();
      }
      setRetraining(false);
      return;
    }

    if (trainingStatus.status === "error") {
      setRetraining(false);
    }
  }, [trainingStatus, retraining, fetchMLData]);

  const handleRetrain = async () => {
    setRetraining(true);
    try {
      const response = await fetch(`${API_BASE_URL}/api/ml/retrain`, {
        method: "POST",
      });
      const data = await response.json();

      if (data?.training_status) {
        setTrainingStatus(data.training_status as TrainingStatus);
      }

      if (data?.status === "error") {
        console.error("Model retraining failed to start:", data?.training_status?.last_error);
        setRetraining(false);
        return;
      }

      await fetchTrainingStatus();
    } catch (error) {
      console.error("Error retraining model:", error);
      setRetraining(false);
      setApiError(
        `Unable to reach the ML API at ${API_BASE_URL}. Ensure the backend server is running and accessible.`,
      );
    }
  };

  const getPriorityColor = (level: string) => {
    switch (level) {
      case "critical":
        return "bg-red-500 hover:bg-red-600";
      case "high":
        return "bg-orange-500 hover:bg-orange-600";
      case "medium":
        return "bg-yellow-500 hover:bg-yellow-600";
      case "low":
        return "bg-green-500 hover:bg-green-600";
      default:
        return "bg-gray-500 hover:bg-gray-600";
    }
  };

  const formatStatusLabel = (status: string) =>
    status
      .split("_")
      .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
      .join(" ");

  const getStepBadgeVariant = (status: string) => {
    switch (status) {
      case "completed":
        return "default";
      case "in_progress":
        return "secondary";
      case "error":
        return "destructive";
      default:
        return "outline";
    }
  };

  // Prepare chart data
  const riskByStateData = insights?.risk_by_state
    ? Object.entries(insights.risk_by_state)
        .map(([state, risk]) => ({
          state,
          risk: Number(risk),
        }))
        .filter(({ risk }) => Number.isFinite(risk))
    : [];

  const insuranceImpactData = insights?.insurance_impact
    ? [
        {
          name: "Low Coverage Areas",
          risk: Number(insights.insurance_impact.avg_risk_with_low_coverage),
          color: "hsl(var(--chart-1))",
        },
        {
          name: "High Coverage Areas",
          risk: Number(insights.insurance_impact.avg_risk_with_high_coverage),
          color: "hsl(var(--chart-2))",
        },
      ].filter(({ risk }) => Number.isFinite(risk))
    : [];

  const hasRiskByStateData = riskByStateData.length > 0;
  const hasInsuranceData = insuranceImpactData.some((entry) => entry.risk > 0);

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <div className="text-center">
          <Activity className="h-12 w-12 animate-pulse mx-auto mb-4 text-primary" />
          <p className="text-muted-foreground">Loading ML insights...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-start justify-between flex-wrap gap-4 mb-6">
            <div>
              <h2 className="text-3xl font-bold text-foreground mb-2 flex items-center gap-3">
                <Brain className="h-8 w-8 text-primary" />
                ML Community Insights
              </h2>
              <p className="text-muted-foreground">
                AI-powered predictions to optimize community health outreach
              </p>
            </div>
            <div className="flex gap-3">
              <Select value={stateFilter} onValueChange={setStateFilter}>
                <SelectTrigger className="w-[180px]">
                  <SelectValue placeholder="Filter by state" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All States</SelectItem>
                  <SelectItem value="TX">Texas</SelectItem>
                  <SelectItem value="LA">Louisiana</SelectItem>
                  <SelectItem value="GA">Georgia</SelectItem>
                </SelectContent>
              </Select>
              <Button
                onClick={handleRetrain}
                disabled={retraining || !!apiError}
                variant="outline"
              >
                {retraining ? "Retraining..." : "Retrain Model"}
              </Button>
            </div>
          </div>
        </div>

        {/* API Error Banner */}
        {apiError && (
          <Alert variant="destructive" className="mb-8 shadow-lg">
            <AlertCircle className="h-5 w-5" />
            <AlertTitle>Unable to reach backend services</AlertTitle>
            <AlertDescription>{apiError}</AlertDescription>
          </Alert>
        )}

        {/* Training Status */}
        {trainingStatus && (
          <Card className="mb-8 shadow-lg">
            <CardHeader className="pb-4">
              <div className="flex flex-wrap items-center justify-between gap-4">
                <div className="flex items-center gap-2">
                  <Activity className="h-5 w-5 text-primary" />
                  <CardTitle className="text-xl font-bold">Model Training Status</CardTitle>
                </div>
                <Badge variant={getStepBadgeVariant(trainingStatus.status)} className="capitalize">
                  {formatStatusLabel(trainingStatus.status)}
                </Badge>
              </div>
              <CardDescription>
                {trainingStatus.status === "idle" && "Model is ready to generate insights."}
                {trainingStatus.status === "in_progress" && "Training is running with the latest events data."}
                {trainingStatus.status === "completed" && "Training completed successfully with the current dataset."}
                {trainingStatus.status === "error" && "Training encountered an issue. Review the details below."}
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <div className="flex items-center justify-between text-sm text-muted-foreground">
                  <span>
                    {trainingStatus.current_step
                      ? trainingStatus.current_step
                      : trainingStatus.status === "completed"
                      ? "Training complete"
                      : formatStatusLabel(trainingStatus.status)}
                  </span>
                  <span className="font-medium text-foreground">{trainingStatus.progress}%</span>
                </div>
                <Progress value={trainingStatus.progress} className="h-2" />
              </div>

              <div className="grid gap-2 sm:grid-cols-2">
                {trainingStatus.steps.map((step) => (
                  <div
                    key={step.id}
                    className="flex items-center justify-between rounded-md border border-border/50 bg-muted/40 px-3 py-2"
                  >
                    <span className="text-sm font-medium text-foreground">{step.label}</span>
                    <Badge variant={getStepBadgeVariant(step.status)} className="text-xs capitalize">
                      {formatStatusLabel(step.status)}
                    </Badge>
                  </div>
                ))}
              </div>

              {trainingStatus.status === "error" && trainingStatus.last_error && (
                <div className="rounded-md border border-red-200 bg-red-100/50 px-3 py-2 text-sm text-red-600">
                  {trainingStatus.last_error}
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* Model Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card className="shadow-lg">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">
                Model Status
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex items-center gap-2">
                <Badge variant={modelStats?.model_trained ? "default" : "destructive"}>
                  {modelStats?.model_trained ? "Trained" : "Not Trained"}
                </Badge>
                <span className="text-xs text-muted-foreground">
                  v{modelStats?.model_version}
                </span>
              </div>
            </CardContent>
          </Card>

          <Card className="shadow-lg">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">
                Training Data
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{modelStats?.training_events || 0}</div>
              <p className="text-xs text-muted-foreground">
                events across {modelStats?.unique_zipcodes || 0} ZIP codes
              </p>
            </CardContent>
          </Card>

          <Card className="shadow-lg">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">
                Avg Risk Rate
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {modelStats?.avg_risk_rate?.toFixed(1) || 0}%
              </div>
              <p className="text-xs text-muted-foreground">predicted community risk</p>
            </CardContent>
          </Card>

          <Card className="shadow-lg">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">
                Avg Attendance
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {modelStats?.avg_attendance || 0}
              </div>
              <p className="text-xs text-muted-foreground">people per event</p>
            </CardContent>
          </Card>
        </div>

        {/* Community Recommendations Table */}
        <Card className="mb-8 shadow-lg">
          <CardHeader>
            <CardTitle className="text-xl font-bold flex items-center gap-2">
              <MapPin className="h-5 w-5 text-primary" />
              Priority Community Recommendations
            </CardTitle>
            <CardDescription>
              Top communities ranked by predicted health impact and need
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Priority</TableHead>
                    <TableHead>Location</TableHead>
                    <TableHead>Risk Rate</TableHead>
                    <TableHead>Expected Attendance</TableHead>
                    <TableHead>High Risk Expected</TableHead>
                    <TableHead>Poverty Rate</TableHead>
                    <TableHead>Reasons</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {recommendations.map((rec, index) => (
                    <TableRow key={index}>
                      <TableCell>
                        <div className="flex items-center gap-2">
                          <Badge className={getPriorityColor(rec.priority_level)}>
                            {rec.priority_level.toUpperCase()}
                          </Badge>
                          <span className="text-sm font-semibold">
                            {rec.priority_score.toFixed(1)}
                          </span>
                        </div>
                      </TableCell>
                      <TableCell>
                        <div className="flex flex-col">
                          <span className="font-medium">{rec.city}, {rec.state}</span>
                          <span className="text-xs text-muted-foreground">{rec.zipcode}</span>
                        </div>
                      </TableCell>
                      <TableCell>
                        <div className="flex items-center gap-1">
                          <AlertTriangle className="h-4 w-4 text-orange-500" />
                          <span className="font-semibold text-orange-600">
                            {rec.predicted_risk_rate.toFixed(1)}%
                          </span>
                        </div>
                      </TableCell>
                      <TableCell>
                        <div className="flex items-center gap-1">
                          <Users className="h-4 w-4 text-blue-500" />
                          <span>{rec.predicted_attendance}</span>
                        </div>
                      </TableCell>
                      <TableCell>
                        <span className="font-semibold text-red-600">
                          {rec.predicted_high_risk_count}
                        </span>
                      </TableCell>
                      <TableCell>
                        <span className="text-sm">{rec.poverty_rate.toFixed(1)}%</span>
                      </TableCell>
                      <TableCell>
                        <ul className="text-xs text-muted-foreground space-y-1">
                          {rec.reasons.map((reason, i) => (
                            <li key={i} className="flex items-start gap-1">
                              <span className="text-primary">•</span>
                              <span>{reason}</span>
                            </li>
                          ))}
                        </ul>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          </CardContent>
        </Card>

        {/* Demographic Insights Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          {/* Risk by State */}
          <Card className="shadow-lg">
            <CardHeader>
              <CardTitle className="text-xl font-bold">Risk Rate by State</CardTitle>
              <CardDescription>Average predicted health risk across states</CardDescription>
            </CardHeader>
            <CardContent>
              {hasRiskByStateData ? (
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={riskByStateData}>
                    <CartesianGrid strokeDasharray="3 3" opacity={0.1} />
                    <XAxis dataKey="state" />
                    <YAxis />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "hsl(var(--card))",
                        border: "1px solid hsl(var(--border))",
                        borderRadius: "8px",
                      }}
                    />
                    <Bar dataKey="risk" fill="hsl(var(--primary))" radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <div className="flex h-[300px] items-center justify-center text-sm text-muted-foreground">
                  No risk data available yet. Retrain the model after adding event records.
                </div>
              )}
            </CardContent>
          </Card>

          {/* Insurance Coverage Impact */}
          <Card className="shadow-lg">
            <CardHeader>
              <CardTitle className="text-xl font-bold">Insurance Coverage Impact</CardTitle>
              <CardDescription>Risk rates by insurance coverage levels</CardDescription>
            </CardHeader>
            <CardContent>
              {hasInsuranceData ? (
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={insuranceImpactData}
                      cx="50%"
                      cy="50%"
                      labelLine={false}
                      label={({ name, risk }) => `${name}: ${Number(risk).toFixed(1)}%`}
                      outerRadius={100}
                      fill="#8884d8"
                      dataKey="risk"
                    >
                      {insuranceImpactData.map((entry, index) => (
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
              ) : (
                <div className="flex h-[300px] items-center justify-center text-sm text-muted-foreground">
                  Insurance impact data will appear after the model has sufficient coverage information.
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Top Risk ZIP Codes */}
        <Card className="shadow-lg">
          <CardHeader>
            <CardTitle className="text-xl font-bold flex items-center gap-2">
              <TrendingUp className="h-5 w-5 text-red-500" />
              Highest Risk Communities
            </CardTitle>
            <CardDescription>
              Communities with the highest historical health risk rates
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {insights?.top_risk_zipcodes?.map((zip, index) => (
                <div
                  key={index}
                  className="flex items-center justify-between p-4 rounded-lg bg-muted/50 hover:bg-muted transition-colors"
                >
                  <div className="flex items-center gap-4">
                    <div className="flex items-center justify-center w-8 h-8 rounded-full bg-red-500 text-white font-bold">
                      {index + 1}
                    </div>
                    <div>
                      <div className="font-medium">
                        {zip.city}, {zip.state}
                      </div>
                      <div className="text-sm text-muted-foreground">ZIP: {zip.zipcode}</div>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <AlertTriangle className="h-5 w-5 text-red-500" />
                    <span className="text-xl font-bold text-red-600">
                      {zip.risk_rate.toFixed(1)}%
                    </span>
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

export default MLInsights;
