import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { 
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Input } from '@/components/ui/input';
import { 
  Filter, 
  X, 
  AlertCircle, 
  Eye, 
  Info,
  Ambulance,
  DollarSign,
  Stethoscope,
  MapPin
} from 'lucide-react';

const PolicyAlertsFilters = ({ onFilterChange }) => {
  const [filters, setFilters] = useState({
    type: 'all',
    category: 'all',
    handled: 'all',
    hasDeadline: 'all',
    searchTerm: ''
  });

  const [activeFiltersCount, setActiveFiltersCount] = useState(0);

  const updateFilter = (key, value) => {
    const newFilters = { ...filters, [key]: value };
    setFilters(newFilters);
    
    // Count active filters
    const count = Object.entries(newFilters).filter(([k, v]) => {
      if (k === 'searchTerm') return v.length > 0;
      return v !== 'all';
    }).length;
    setActiveFiltersCount(count);
    
    onFilterChange?.(newFilters);
  };

  const clearAllFilters = () => {
    const resetFilters = {
      type: 'all',
      category: 'all',
      handled: 'all',
      hasDeadline: 'all',
      searchTerm: ''
    };
    setFilters(resetFilters);
    setActiveFiltersCount(0);
    onFilterChange?.(resetFilters);
  };

  const getTypeIcon = (type) => {
    switch(type) {
      case 'URGENT': return <AlertCircle className="h-4 w-4" />;
      case 'MONITOR': return <Eye className="h-4 w-4" />;
      case 'FYI': return <Info className="h-4 w-4" />;
      default: return null;
    }
  };

  const getCategoryIcon = (category) => {
    switch(category) {
      case 'mobile_health_ops': return <Ambulance className="h-4 w-4" />;
      case 'funding_grants': return <DollarSign className="h-4 w-4" />;
      case 'screening_regulations': return <Stethoscope className="h-4 w-4" />;
      case 'expansion_planning': return <MapPin className="h-4 w-4" />;
      default: return null;
    }
  };

  return (
    <Card className="mb-6">
      <CardHeader>
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Filter className="h-5 w-5" />
            <CardTitle className="text-lg">Filter Policy Alerts</CardTitle>
            {activeFiltersCount > 0 && (
              <Badge variant="secondary">{activeFiltersCount} active</Badge>
            )}
          </div>
          {activeFiltersCount > 0 && (
            <Button 
              variant="ghost" 
              size="sm" 
              onClick={clearAllFilters}
              className="text-muted-foreground hover:text-foreground"
            >
              <X className="h-4 w-4 mr-1" />
              Clear All
            </Button>
          )}
        </div>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
          {/* Search */}
          <div className="lg:col-span-2">
            <label className="text-sm font-medium mb-2 block">Search</label>
            <Input
              placeholder="Search title or summary..."
              value={filters.searchTerm}
              onChange={(e) => updateFilter('searchTerm', e.target.value)}
              className="w-full"
            />
          </div>

          {/* Alert Type */}
          <div>
            <label className="text-sm font-medium mb-2 block">Alert Type</label>
            <Select value={filters.type} onValueChange={(v) => updateFilter('type', v)}>
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Types</SelectItem>
                <SelectItem value="URGENT">
                  <div className="flex items-center gap-2">
                    {getTypeIcon('URGENT')}
                    Urgent
                  </div>
                </SelectItem>
                <SelectItem value="MONITOR">
                  <div className="flex items-center gap-2">
                    {getTypeIcon('MONITOR')}
                    Monitor
                  </div>
                </SelectItem>
                <SelectItem value="FYI">
                  <div className="flex items-center gap-2">
                    {getTypeIcon('FYI')}
                    FYI
                  </div>
                </SelectItem>
              </SelectContent>
            </Select>
          </div>

          {/* Category */}
          <div>
            <label className="text-sm font-medium mb-2 block">Category</label>
            <Select value={filters.category} onValueChange={(v) => updateFilter('category', v)}>
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Categories</SelectItem>
                <SelectItem value="mobile_health_ops">
                  <div className="flex items-center gap-2">
                    {getCategoryIcon('mobile_health_ops')}
                    Mobile Health
                  </div>
                </SelectItem>
                <SelectItem value="funding_grants">
                  <div className="flex items-center gap-2">
                    {getCategoryIcon('funding_grants')}
                    Funding & Grants
                  </div>
                </SelectItem>
                <SelectItem value="screening_regulations">
                  <div className="flex items-center gap-2">
                    {getCategoryIcon('screening_regulations')}
                    Regulations
                  </div>
                </SelectItem>
                <SelectItem value="expansion_planning">
                  <div className="flex items-center gap-2">
                    {getCategoryIcon('expansion_planning')}
                    Expansion
                  </div>
                </SelectItem>
              </SelectContent>
            </Select>
          </div>

          {/* Status */}
          <div>
            <label className="text-sm font-medium mb-2 block">Status</label>
            <Select value={filters.handled} onValueChange={(v) => updateFilter('handled', v)}>
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Status</SelectItem>
                <SelectItem value="false">Unhandled</SelectItem>
                <SelectItem value="true">Handled</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </div>

        {/* Additional Row for Deadline Filter */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4 mt-4">
          <div>
            <label className="text-sm font-medium mb-2 block">Deadline</label>
            <Select value={filters.hasDeadline} onValueChange={(v) => updateFilter('hasDeadline', v)}>
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All</SelectItem>
                <SelectItem value="true">Has Deadline</SelectItem>
                <SelectItem value="false">No Deadline</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </div>

        {/* Active Filters Summary */}
        {activeFiltersCount > 0 && (
          <div className="mt-4 pt-4 border-t">
            <p className="text-sm text-muted-foreground mb-2">Active filters:</p>
            <div className="flex flex-wrap gap-2">
              {filters.searchTerm && (
                <Badge variant="outline" className="gap-1">
                  Search: "{filters.searchTerm}"
                  <X 
                    className="h-3 w-3 cursor-pointer" 
                    onClick={() => updateFilter('searchTerm', '')}
                  />
                </Badge>
              )}
              {filters.type !== 'all' && (
                <Badge variant="outline" className="gap-1">
                  Type: {filters.type}
                  <X 
                    className="h-3 w-3 cursor-pointer" 
                    onClick={() => updateFilter('type', 'all')}
                  />
                </Badge>
              )}
              {filters.category !== 'all' && (
                <Badge variant="outline" className="gap-1">
                  Category: {filters.category.replace(/_/g, ' ')}
                  <X 
                    className="h-3 w-3 cursor-pointer" 
                    onClick={() => updateFilter('category', 'all')}
                  />
                </Badge>
              )}
              {filters.handled !== 'all' && (
                <Badge variant="outline" className="gap-1">
                  Status: {filters.handled === 'true' ? 'Handled' : 'Unhandled'}
                  <X 
                    className="h-3 w-3 cursor-pointer" 
                    onClick={() => updateFilter('handled', 'all')}
                  />
                </Badge>
              )}
              {filters.hasDeadline !== 'all' && (
                <Badge variant="outline" className="gap-1">
                  {filters.hasDeadline === 'true' ? 'Has Deadline' : 'No Deadline'}
                  <X 
                    className="h-3 w-3 cursor-pointer" 
                    onClick={() => updateFilter('hasDeadline', 'all')}
                  />
                </Badge>
              )}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
};

export default PolicyAlertsFilters;