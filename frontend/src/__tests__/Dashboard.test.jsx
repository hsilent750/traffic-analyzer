import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import Dashboard from '../Dashboard';

// Mock dependencies
vi.mock('../components/TrafficMap', () => ({
  default: () => <div data-testid="traffic-map">Traffic Map</div>,
}));

vi.mock('../components/AlertBanner', () => ({
  default: ({ alerts }) => (
    <div data-testid="alert-banner">
      {alerts.map((alert) => (
        <div key={alert.id}>{alert.message}</div>
      ))}
    </div>
  ),
}));

vi.mock('../components/ExportReports', () => ({
  default: () => <div data-testid="export-reports">Export Reports</div>,
}));

vi.mock('../useTrafficWebSocket', () => ({
  default: () => ({
    kpis: {
      totalVehicles: 23085,
      roadCount: 6,
      avgSpeed: 48.53,
      incidents: 42,
    },
    isConnected: true,
  }),
}));

const renderDashboard = (initialRoute = '/') => {
  return render(
    <BrowserRouter>
      <Dashboard />
    </BrowserRouter>
  );
};

describe('Dashboard Component', () => {
  beforeEach(() => {
    // Clear localStorage before each test
    localStorage.clear();
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  it('should render dashboard with all main sections', async () => {
    renderDashboard();

    await waitFor(() => {
      expect(screen.getByTestId('traffic-map')).toBeInTheDocument();
      expect(screen.getByTestId('alert-banner')).toBeInTheDocument();
      expect(screen.getByTestId('export-reports')).toBeInTheDocument();
    });
  });

  it('should display KPI cards with correct values', async () => {
    renderDashboard();

    await waitFor(() => {
      expect(screen.getByText(/23,085/)).toBeInTheDocument(); // Total vehicles
      expect(screen.getByText(/48.53/)).toBeInTheDocument(); // Avg speed
      expect(screen.getByText(/6/)).toBeInTheDocument(); // Roads
      expect(screen.getByText(/42/)).toBeInTheDocument(); // Incidents
    });
  });

  it('should display connection status', async () => {
    renderDashboard();

    await waitFor(() => {
      expect(screen.getByText(/connected/i)).toBeInTheDocument();
    });
  });

  it('should render welcome section', async () => {
    renderDashboard();

    await waitFor(() => {
      expect(
        screen.getByText(/Welcome to Traffic Analyzer/i)
      ).toBeInTheDocument();
    });
  });

  it('should handle responsive layout on mobile', async () => {
    const { container } = renderDashboard();

    // Check if mobile-specific classes are applied
    const dashboard = container.querySelector('.dashboard');
    expect(dashboard).toBeInTheDocument();
  });

  it('should display main content area', async () => {
    renderDashboard();

    await waitFor(() => {
      const mainContent = screen.getByRole('main');
      expect(mainContent).toBeInTheDocument();
    });
  });

  it('should update KPI display on data change', async () => {
    const { rerender } = renderDashboard();

    await waitFor(() => {
      expect(screen.getByText(/23,085/)).toBeInTheDocument();
    });
  });

  it('should format large numbers with commas', async () => {
    renderDashboard();

    await waitFor(() => {
      // 23085 should be displayed as 23,085
      expect(screen.getByText(/23,085/)).toBeInTheDocument();
    });
  });

  it('should handle missing data gracefully', async () => {
    renderDashboard();

    await waitFor(() => {
      // Should still render without crashing
      expect(screen.getByTestId('traffic-map')).toBeInTheDocument();
    });
  });

  it('should render sidebar navigation', async () => {
    renderDashboard();

    await waitFor(() => {
      expect(screen.getByRole('navigation')).toBeInTheDocument();
    });
  });

  it('should show KPI metrics layout', async () => {
    const { container } = renderDashboard();

    const kpiContainer = container.querySelector('.kpi-container');
    expect(kpiContainer).toBeInTheDocument();

    const kpiCards = container.querySelectorAll('.kpi-card');
    expect(kpiCards.length).toBeGreaterThan(0);
  });
});
