import { Calendar } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

interface DateRangeFilterProps {
  value: string;
  onChange: (value: string) => void;
}

export const DateRangeFilter = ({ value, onChange }: DateRangeFilterProps) => {
  return (
    <div className="flex items-center gap-3 bg-card border border-border rounded-lg px-4 py-2 shadow-sm">
      <Calendar className="h-4 w-4 text-muted-foreground" />
      <span className="text-sm font-medium text-foreground">Compare:</span>
      <Select value={value} onValueChange={onChange}>
        <SelectTrigger className="w-[180px] border-0 bg-transparent focus:ring-0 focus:ring-offset-0">
          <SelectValue placeholder="Select period" />
        </SelectTrigger>
        <SelectContent>
          <SelectItem value="today">Last 24 Hours</SelectItem>
          <SelectItem value="week">Last Week</SelectItem>
          <SelectItem value="month">Last Month</SelectItem>
          <SelectItem value="quarter">Last Quarter</SelectItem>
          <SelectItem value="year">Year to Date</SelectItem>
        </SelectContent>
      </Select>
    </div>
  );
};
