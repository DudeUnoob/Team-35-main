import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { TrendingUp, TrendingDown } from "lucide-react";
import { cn } from "@/lib/utils";

interface MetricCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  trend?: {
    value: string;
    direction: "up" | "down";
  };
  icon?: React.ReactNode;
  variant?: "default" | "success" | "accent";
}

export const MetricCard = ({
  title,
  value,
  subtitle,
  trend,
  icon,
  variant = "default",
}: MetricCardProps) => {
  return (
    <Card
      className={cn(
        "transition-all duration-300 hover:shadow-lg hover:-translate-y-1",
        variant === "success" && "border-success/20 bg-gradient-to-br from-success/5 to-transparent",
        variant === "accent" && "border-accent/20 bg-gradient-to-br from-accent/5 to-transparent"
      )}
    >
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium text-muted-foreground">
          {title}
        </CardTitle>
        {icon && <div className="text-muted-foreground">{icon}</div>}
      </CardHeader>
      <CardContent>
        <div className="text-3xl font-bold text-foreground">{value}</div>
        {subtitle && (
          <p className="text-xs text-muted-foreground mt-1">{subtitle}</p>
        )}
        {trend && (
          <div className="flex items-center mt-2">
            {trend.direction === "up" ? (
              <TrendingUp className="mr-1 h-4 w-4 text-success" />
            ) : (
              <TrendingDown className="mr-1 h-4 w-4 text-destructive" />
            )}
            <span
              className={cn(
                "text-xs font-medium",
                trend.direction === "up" ? "text-success" : "text-destructive"
              )}
            >
              {trend.value}
            </span>
            <span className="text-xs text-muted-foreground ml-1">vs 2024</span>
          </div>
        )}
      </CardContent>
    </Card>
  );
};
