import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import AnalyticsPage from '../pages/AnalyticsPage';

// Mock Recharts
vi.mock('recharts', () => ({
  LineChart: ({ children, data }) => <div data-testid="line-chart">{children}</div>,
  BarChart: ({ children, data }) => <div data-testid="bar-chart">{children}</div>,
  AreaChart: ({ children, data }) => <div data-testid="area-chart">{children}</div>,
  PieChart: ({ children, data }) => <div data-testid="pie-chart">{children}</div>,
  XAxis: () => <div data-testid="x-axis" />,
  YAxis: () => <div data-testid="y-axis" />,
  CartesianGrid: () => <div data-testid="cartesian-grid" />,
  Tooltip: () => <div data-testid="tooltip" />,
  Legend: () => <div data-testid="legend" />,
  Line: ({ dataKey }) => <div data-testid={`line-${dataKey}`} />,
  Bar: ({ dataKey }) => <div data-testid={`bar-${dataKey}`} />,
  Area: ({ dataKey }) => <div data-testid={`area-${dataKey}`} />,
  Pie: ({ dataKey, data }) => <div data-testid="pie-data" />,
  Cell: () => <div data-testid="cell" />,
  ResponsiveContainer: ({ children }) => <div data-testid="responsive-container">{children}</div>
}));

// Mock API calls
global.fetch = vi.fn();

describe('AnalyticsPage Component', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    fetch.mockClear();
  });

  const mockHourlyData = [
    { hour: 0, vehicles: 250, avgSpeed: 45.5, incidents: 2 },
    { hour: 1, vehicles: 180, avgSpeed: 52.3, incidents: 1 },
    { hour: 2, vehicles: 120, avgSpeed: 65.0, incidents: 0 }
  ];

  const mockSummaryData = {
    totalVehicles: 5000,
    avgSpeed: 48.5,
    minSpeed: 15,
    maxSpeed: 85,
    highCongestion: 35.2,
    mediumCongestion: 45,
    lowCongestion: 19.8
  };

  it('should render analytics page with title', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockHourlyData
    });

    render(<AnalyticsPage />);
    
    await waitFor(() => {
      expect(screen.getByText(/Traffic Analytics/i)).toBeInTheDocument();
    });
  });

  it('should display all four chart types', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockHourlyData
    });

    render(<AnalyticsPage />);
    
    await waitFor(() => {
      expect(screen.getByTestId('line-chart')).toBeInTheDocument();
      expect(screen.getByTestId('bar-chart')).toBeInTheDocument();
      expect(screen.getByTestId('area-chart')).toBeInTheDocument();
      expect(screen.getByTestId('pie-chart')).toBeInTheDocument();
    });
  });

  it('should have date range filter inputs', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockHourlyData
    });

    render(<AnalyticsPage />);
    
    await waitFor(() => {
      const dateInputs = screen.getAllByRole('textbox', { type: 'date' });
      expect(dateInputs.length).toBeGreaterThanOrEqual(2);
    });
  });

  it('should display responsive container for charts', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockHourlyData
    });

    render(<AnalyticsPage />);
    
    await waitFor(() => {
      expect(screen.getByTestId('responsive-container')).toBeInTheDocument();
    });
  });

  it('should handle API errors gracefully', async () => {
    fetch.mockRejectedValueOnce(new Error('API Error'));

    render(<AnalyticsPage />);
    
    await waitFor(() => {
      // Page should still render even on error
      expect(screen.getByText(/Traffic Analytics/i)).toBeInTheDocument();
    });
  });

  it('should format hourly data correctly', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockHourlyData
    });

    render(<AnalyticsPage />);
    
    await waitFor(() => {
      // Verify data is loaded
      expect(fetch).toHaveBeenCalled();
    });
  });

  it('should have proper chart grid structure', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockHourlyData
    });

    render(<AnalyticsPage />);
    
    await waitFor(() => {
      expect(screen.getByTestId('cartesian-grid')).toBeInTheDocument();
    });
  });

  it('should include chart tooltips', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockHourlyData
    });

    render(<AnalyticsPage />);
    
    await waitFor(() => {
      expect(screen.getByTestId('tooltip')).toBeInTheDocument();
    });
  });

  it('should include chart legend', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockHourlyData
    });

    render(<AnalyticsPage />);
    
    await waitFor(() => {
      expect(screen.getByTestId('legend')).toBeInTheDocument();
    });
  });

  it('should display axes on charts', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockHourlyData
    });

    render(<AnalyticsPage />);
    
    await waitFor(() => {
      expect(screen.getByTestId('x-axis')).toBeInTheDocument();
      expect(screen.getByTestId('y-axis')).toBeInTheDocument();
    });
  });

  it('should handle empty data', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => []
    });

    render(<AnalyticsPage />);
    
    await waitFor(() => {
      // Should still render
      expect(screen.getByText(/Traffic Analytics/i)).toBeInTheDocument();
    });
  });
});
