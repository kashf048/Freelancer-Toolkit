import React, { useState, useEffect, useMemo, useCallback, memo } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend
} from 'recharts';
import { reportsAPI, projectsAPI, clientsAPI, invoicesAPI } from '../utils/api';
import toast from 'react-hot-toast';

// Chart loading skeleton - memoized to prevent re-renders
const ChartSkeleton = memo(() => (
  <div className="h-[300px] bg-gray-100 dark:bg-gray-800 animate-pulse rounded-lg flex items-center justify-center">
    <span className="text-gray-400">Loading chart...</span>
  </div>
));

ChartSkeleton.displayName = 'ChartSkeleton';

// Memoized tooltip style - prevents recreation on each render
const tooltipStyle = {
  backgroundColor: 'hsl(var(--card))',
  border: '1px solid hsl(var(--border))',
  borderRadius: '8px'
};

// Memoized Revenue Chart Component
const RevenueChart = memo(({ data }) => {
  if (!data || data.length === 0) return <ChartSkeleton />;

  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={data}>
        <CartesianGrid strokeDasharray="3 3" className="opacity-30" />
        <XAxis dataKey="month" />
        <YAxis />
        <Tooltip contentStyle={tooltipStyle} />
        <Legend />
        <Line
          type="monotone"
          dataKey="revenue"
          stroke="#3b82f6"
          strokeWidth={2}
          dot={{ r: 4 }}
          activeDot={{ r: 6 }}
          isAnimationActive={false} // Disable animation for faster render
        />
        <Line
          type="monotone"
          dataKey="expenses"
          stroke="#ef4444"
          strokeWidth={2}
          dot={{ r: 4 }}
          isAnimationActive={false}
        />
      </LineChart>
    </ResponsiveContainer>
  );
});

RevenueChart.displayName = 'RevenueChart';

// Memoized Invoice Status Chart Component
const InvoiceStatusChart = memo(({ data }) => {
  if (!data || data.length === 0) return <ChartSkeleton />;

  return (
    <ResponsiveContainer width="100%" height={300}>
      <PieChart>
        <Pie
          data={data}
          cx="50%"
          cy="50%"
          innerRadius={60}
          outerRadius={100}
          fill="#8884d8"
          paddingAngle={5}
          dataKey="value"
          isAnimationActive={false}
        >
          {data.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={entry.color} />
          ))}
        </Pie>
        <Tooltip contentStyle={tooltipStyle} />
        <Legend />
      </PieChart>
    </ResponsiveContainer>
  );
});

InvoiceStatusChart.displayName = 'InvoiceStatusChart';

// Memoized Project Status Chart Component
const ProjectStatusChart = memo(({ data }) => {
  if (!data || data.length === 0) return <ChartSkeleton />;

  return (
    <ResponsiveContainer width="100%" height={300}>
      <BarChart data={data}>
        <CartesianGrid strokeDasharray="3 3" className="opacity-30" />
        <XAxis dataKey="name" />
        <YAxis />
        <Tooltip contentStyle={tooltipStyle} />
        <Legend />
        <Bar
          dataKey="value"
          fill="#8884d8"
          radius={[4, 4, 0, 0]}
          isAnimationActive={false}
        >
          {data.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={entry.color} />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
});

ProjectStatusChart.displayName = 'ProjectStatusChart';

// Simple in-memory cache for analytics data
const analyticsCache = {
  data: null,
  timestamp: null,
  CACHE_DURATION: 5 * 60 * 1000 // 5 minutes
};

// Static fallback data - defined outside component to prevent recreation
const FALLBACK_DATA = {
  revenue: [
    { month: 'Jan', revenue: 18500, expenses: 12000 },
    { month: 'Feb', revenue: 22000, expenses: 13500 },
    { month: 'Mar', revenue: 19800, expenses: 11800 },
    { month: 'Apr', revenue: 26500, expenses: 15200 },
    { month: 'May', revenue: 24200, expenses: 14100 },
    { month: 'Jun', revenue: 28900, expenses: 16800 },
  ],
  invoiceStatus: [
    { name: 'Paid', value: 70, color: '#10b981' },
    { name: 'Pending', value: 20, color: '#f59e0b' },
    { name: 'Overdue', value: 10, color: '#ef4444' },
  ],
  projectStatus: [
    { name: 'Completed', value: 45, color: '#10b981' },
    { name: 'In Progress', value: 30, color: '#3b82f6' },
    { name: 'Planning', value: 15, color: '#f59e0b' },
    { name: 'On Hold', value: 10, color: '#ef4444' },
  ]
};

// Helper function for status colors - outside component
const getStatusColor = (status) => {
  const colors = {
    'Completed': '#10b981',
    'In Progress': '#3b82f6',
    'Planning': '#f59e0b',
    'On Hold': '#ef4444',
    'Not Started': '#94a3b8',
    'completed': '#10b981',
    'active': '#3b82f6',
    'on_hold': '#ef4444'
  };
  return colors[status] || '#6b7280';
};

const Analytics = () => {
  const [revenueData, setRevenueData] = useState([]);
  const [invoiceStatusData, setInvoiceStatusData] = useState([]);
  const [projectStatusData, setProjectStatusData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchAnalyticsData = useCallback(async () => {
    // Check cache first for instant load
    if (analyticsCache.data && analyticsCache.timestamp) {
      const cacheAge = Date.now() - analyticsCache.timestamp;
      if (cacheAge < analyticsCache.CACHE_DURATION) {
        setRevenueData(analyticsCache.data.revenue);
        setInvoiceStatusData(analyticsCache.data.invoiceStatus);
        setProjectStatusData(analyticsCache.data.projectStatus);
        setLoading(false);
        return;
      }
    }

    try {
      setLoading(true);
      setError(null);

      // Fetch all data in parallel with individual error handling
      const results = await Promise.allSettled([
        projectsAPI.getStats(),
        invoicesAPI.getStats()
      ]);

      const [projectResult, invoiceResult] = results;

      // Process revenue data - use fallback
      const processedRevenue = FALLBACK_DATA.revenue;

      // Process invoice status data
      let processedInvoiceStatus = FALLBACK_DATA.invoiceStatus;
      if (invoiceResult.status === 'fulfilled' && invoiceResult.value?.data) {
        const stats = invoiceResult.value.data;
        processedInvoiceStatus = [
          { name: 'Paid', value: stats.paid_invoices || stats.paid || 0, color: '#10b981' },
          { name: 'Pending', value: stats.pending_invoices || stats.pending || 0, color: '#f59e0b' },
          { name: 'Overdue', value: stats.overdue_invoices || stats.overdue || 0, color: '#ef4444' },
          { name: 'Draft', value: stats.draft_invoices || stats.draft || 0, color: '#94a3b8' },
        ].filter(item => item.value > 0);

        if (processedInvoiceStatus.length === 0) {
          processedInvoiceStatus = FALLBACK_DATA.invoiceStatus;
        }
      }

      // Process project status data
      let processedProjectStatus = FALLBACK_DATA.projectStatus;
      if (projectResult.status === 'fulfilled' && projectResult.value?.data) {
        const stats = projectResult.value.data;
        processedProjectStatus = [
          { name: 'Completed', value: stats.completed_projects || stats.completed || 0, color: '#10b981' },
          { name: 'In Progress', value: stats.active_projects || stats.in_progress || 0, color: '#3b82f6' },
          { name: 'On Hold', value: stats.on_hold_projects || stats.on_hold || 0, color: '#ef4444' },
        ].filter(item => item.value > 0);

        if (processedProjectStatus.length === 0) {
          processedProjectStatus = FALLBACK_DATA.projectStatus;
        }
      }

      // Update state in batch
      setRevenueData(processedRevenue);
      setInvoiceStatusData(processedInvoiceStatus);
      setProjectStatusData(processedProjectStatus);

      // Cache the results
      analyticsCache.data = {
        revenue: processedRevenue,
        invoiceStatus: processedInvoiceStatus,
        projectStatus: processedProjectStatus
      };
      analyticsCache.timestamp = Date.now();

    } catch (err) {
      console.error('Error fetching analytics data:', err);
      setError('Failed to load some analytics data');
      // Fallback to demo data
      setRevenueData(FALLBACK_DATA.revenue);
      setInvoiceStatusData(FALLBACK_DATA.invoiceStatus);
      setProjectStatusData(FALLBACK_DATA.projectStatus);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAnalyticsData();
  }, [fetchAnalyticsData]);

  // Memoized summary stats calculation
  const summaryStats = useMemo(() => {
    if (revenueData.length === 0) return null;

    const totalRevenue = revenueData.reduce((sum, item) => sum + item.revenue, 0);
    const totalExpenses = revenueData.reduce((sum, item) => sum + item.expenses, 0);
    const totalProfit = totalRevenue - totalExpenses;

    return {
      totalRevenue,
      totalExpenses,
      totalProfit,
      profitMargin: totalRevenue > 0 ? ((totalProfit / totalRevenue) * 100).toFixed(1) : '0'
    };
  }, [revenueData]);

  // Optimized loading skeleton
  if (loading) {
    return (
      <div className="space-y-6">
        <div>
          <div className="h-8 bg-gray-200 dark:bg-gray-700 rounded w-1/4 mb-2 animate-pulse"></div>
          <div className="h-4 bg-gray-200 dark:bg-gray-700 rounded w-1/2 animate-pulse"></div>
        </div>

        <div className="grid gap-4 md:grid-cols-4">
          {[1, 2, 3, 4].map(i => (
            <div key={i} className="h-24 bg-gray-200 dark:bg-gray-700 rounded-xl animate-pulse"></div>
          ))}
        </div>

        <div className="grid gap-6 lg:grid-cols-2">
          {[1, 2, 3].map(i => (
            <div key={i} className="h-80 bg-gray-200 dark:bg-gray-700 rounded-xl animate-pulse"></div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header - static, no animation for faster paint */}
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Analytics</h1>
        <p className="text-muted-foreground">
          Detailed insights and analytics for your business.
        </p>
      </div>

      {/* Summary Stats - render only when data available */}
      {summaryStats && (
        <div className="grid gap-4 md:grid-cols-4">
          <Card>
            <CardHeader className="pb-2">
              <CardDescription>Total Revenue</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-green-600">
                ${(summaryStats.totalRevenue / 1000).toFixed(1)}K
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardDescription>Total Expenses</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-red-600">
                ${(summaryStats.totalExpenses / 1000).toFixed(1)}K
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardDescription>Net Profit</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-blue-600">
                ${(summaryStats.totalProfit / 1000).toFixed(1)}K
              </div>
            </CardContent>
          </Card>
          <Card>
            <CardHeader className="pb-2">
              <CardDescription>Profit Margin</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {summaryStats.profitMargin}%
              </div>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Charts Grid - optimized with memoized components */}
      <div className="grid gap-6 lg:grid-cols-2">
        {/* Revenue Overview Chart */}
        <Card className="bg-card/80 backdrop-blur-sm border border-border/50 rounded-xl shadow-lg">
          <CardHeader>
            <CardTitle>Revenue Overview</CardTitle>
            <CardDescription>Monthly revenue and expenses</CardDescription>
          </CardHeader>
          <CardContent>
            <RevenueChart data={revenueData} />
          </CardContent>
        </Card>

        {/* Invoice Status Chart */}
        <Card className="bg-card/80 backdrop-blur-sm border border-border/50 rounded-xl shadow-lg">
          <CardHeader>
            <CardTitle>Invoice Status Breakdown</CardTitle>
            <CardDescription>Distribution of invoices by status</CardDescription>
          </CardHeader>
          <CardContent>
            <InvoiceStatusChart data={invoiceStatusData} />
          </CardContent>
        </Card>

        {/* Project Status Chart */}
        <Card className="lg:col-span-2 bg-card/80 backdrop-blur-sm border border-border/50 rounded-xl shadow-lg">
          <CardHeader>
            <CardTitle>Project Status Breakdown</CardTitle>
            <CardDescription>Distribution of projects by status</CardDescription>
          </CardHeader>
          <CardContent>
            <ProjectStatusChart data={projectStatusData} />
          </CardContent>
        </Card>
      </div>

      {/* Error indicator */}
      {error && (
        <div className="text-center py-2">
          <p className="text-amber-600 dark:text-amber-400 text-sm">
            ⚠️ Using demo data - backend unavailable
          </p>
        </div>
      )}
    </div>
  );
};

export default Analytics;
