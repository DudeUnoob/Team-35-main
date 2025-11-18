import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { TrendingUp, Heart, Activity } from "lucide-react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";

const progressData = [
  { month: "Month 1", cholesterol: 185, bloodPressure: 142 },
  { month: "Month 2", cholesterol: 178, bloodPressure: 138 },
  { month: "Month 3", cholesterol: 170, bloodPressure: 135 },
  { month: "Month 4", cholesterol: 162, bloodPressure: 132 },
  { month: "Month 5", cholesterol: 153, bloodPressure: 128 },
  { month: "Month 6", cholesterol: 145, bloodPressure: 125 },
];


const HealthOutcomes = () => {
  return (
    <div className="min-h-screen bg-background">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h2 className="text-3xl font-bold text-foreground mb-2">
            Tracking Progress
          </h2>
          <p className="text-muted-foreground">
            Real health outcomes and success stories from our community
          </p>
        </div>

        {/* Key Statistics */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card className="border-success/20 bg-gradient-to-br from-success/5 to-transparent">
            <CardContent className="pt-6">
              <div className="flex items-center justify-between mb-2">
                <TrendingUp className="h-8 w-8 text-success" />
                <Badge variant="outline" className="border-success text-success">
                  Excellent
                </Badge>
              </div>
              <div className="text-3xl font-bold text-foreground">89</div>
              <p className="text-sm text-muted-foreground">People Rescreened</p>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between mb-2">
                <Heart className="h-8 w-8 text-accent" />
              </div>
              <div className="text-3xl font-bold text-foreground">67%</div>
              <p className="text-sm text-muted-foreground">
                Improved Cholesterol
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="pt-6">
              <div className="flex items-center justify-between mb-2">
                <Activity className="h-8 w-8 text-primary" />
              </div>
              <div className="text-3xl font-bold text-foreground">73%</div>
              <p className="text-sm text-muted-foreground">
                Improved Blood Pressure
              </p>
            </CardContent>
          </Card>

          <Card className="border-accent/20 bg-gradient-to-br from-accent/5 to-transparent">
            <CardContent className="pt-6">
              <div className="text-3xl font-bold text-foreground">-22</div>
              <p className="text-sm text-muted-foreground">
                Avg. LDL Reduction (points)
              </p>
              <p className="text-xs text-success mt-2">After 6 months</p>
            </CardContent>
          </Card>
        </div>

        {/* Progress Chart */}
        <Card className="mb-8 shadow-lg">
          <CardHeader>
            <CardTitle className="text-xl font-bold">
              Average Progress Over Time
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={350}>
              <LineChart data={progressData}>
                <CartesianGrid strokeDasharray="3 3" opacity={0.1} />
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "hsl(var(--card))",
                    border: "1px solid hsl(var(--border))",
                    borderRadius: "8px",
                  }}
                />
                <Legend />
                <Line
                  type="monotone"
                  dataKey="cholesterol"
                  stroke="hsl(var(--chart-1))"
                  strokeWidth={2}
                  name="LDL Cholesterol"
                  dot={{ fill: "hsl(var(--chart-1))", r: 4 }}
                />
                <Line
                  type="monotone"
                  dataKey="bloodPressure"
                  stroke="hsl(var(--chart-2))"
                  strokeWidth={2}
                  name="Blood Pressure (Systolic)"
                  dot={{ fill: "hsl(var(--chart-2))", r: 4 }}
                />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

      </div>
    </div>
  );
};

export default HealthOutcomes;
