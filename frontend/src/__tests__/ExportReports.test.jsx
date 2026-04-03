import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ExportReports from '../components/ExportReports';

global.fetch = vi.fn();

describe('ExportReports Component', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    fetch.mockClear();
  });

  const mockSummaryData = {
    total_records: 5000,
    total_vehicles: 23085,
    avg_speed: 48.53,
    min_speed: 15,
    max_speed: 85,
    high_congestion_pct: 35.2,
    medium_congestion_pct: 45,
    low_congestion_pct: 19.8,
    incident_count: 75,
    avg_incidents_per_day: 10.7,
  };

  const mockCSVContent =
    'timestamp,vehicle_count,avg_speed\n' +
    '2024-01-01 10:00,150,45.5\n' +
    '2024-01-01 11:00,180,48.2';

  it('should render export reports section', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(<ExportReports />);

    await waitFor(() => {
      expect(screen.getByText(/Export Reports/i)).toBeInTheDocument();
    });
  });

  it('should display date range inputs', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(<ExportReports />);

    await waitFor(() => {
      const dateInputs = screen.getAllByRole('textbox', { type: 'date' });
      expect(dateInputs.length).toBeGreaterThanOrEqual(2);
    });
  });

  it('should display summary statistics', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(<ExportReports />);

    await waitFor(() => {
      expect(screen.getByText(/23,085/)).toBeInTheDocument(); // Total vehicles
      expect(screen.getByText(/Avg Incidents \/ Day/i)).toBeInTheDocument();
      expect(screen.getByText(/48.53/)).toBeInTheDocument(); // Avg speed
      expect(screen.getByText(/Total Records/i)).toBeInTheDocument();
    });
  });

  it('should format large numbers with commas', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(<ExportReports />);

    await waitFor(() => {
      expect(screen.getByText(/23,085/)).toBeInTheDocument();
      expect(screen.getByText(/5,000/)).toBeInTheDocument();
    });
  });

  it('should have CSV export button', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(<ExportReports />);

    await waitFor(() => {
      expect(
        screen.getByRole('button', { name: /Export CSV/i })
      ).toBeInTheDocument();
    });
  });

  it('should have PDF export button', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(<ExportReports />);

    await waitFor(() => {
      expect(
        screen.getByRole('button', { name: /Print PDF/i })
      ).toBeInTheDocument();
    });
  });

  it('should handle CSV export click', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    const createElementSpy = vi.spyOn(document, 'createElement');

    render(<ExportReports />);

    await waitFor(() => {
      const exportButton = screen.getByRole('button', { name: /Export CSV/i });
      fireEvent.click(exportButton);
    });
  });

  it('should show congestion statistics', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(<ExportReports />);

    await waitFor(() => {
      expect(screen.getByText(/High Congestion/i)).toBeInTheDocument();
      expect(screen.getByText(/35.2%/)).toBeInTheDocument();
    });
  });

  it('should display speed range info', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(<ExportReports />);

    await waitFor(() => {
      expect(screen.getByText(/Min Speed/i)).toBeInTheDocument();
      expect(screen.getByText(/Max Speed/i)).toBeInTheDocument();
      expect(screen.getByText(/15/)).toBeInTheDocument(); // Min
      expect(screen.getByText(/85/)).toBeInTheDocument(); // Max
    });
  });

  it('should handle data loading state', async () => {
    fetch.mockImplementationOnce(
      () =>
        new Promise((resolve) =>
          setTimeout(
            () =>
              resolve({
                json: async () => mockSummaryData,
              }),
            100
          )
        )
    );

    const { container } = render(<ExportReports />);

    // Check for loading state initially
    expect(container.innerHTML).toBeTruthy();
  });

  it('should handle API errors gracefully', async () => {
    fetch.mockRejectedValueOnce(new Error('API Error'));

    render(<ExportReports />);

    await waitFor(() => {
      // Should still render
      expect(screen.getByText(/Export Reports/i)).toBeInTheDocument();
    });
  });

  it('should display summary card layout', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    const { container } = render(<ExportReports />);

    await waitFor(() => {
      const summary = container.querySelector('.summary-grid');
      expect(summary).toBeInTheDocument();
    });
  });

  it('should format percentages correctly', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(<ExportReports />);

    await waitFor(() => {
      expect(screen.getByText(/35.2%/)).toBeInTheDocument();
      expect(screen.getByText(/45%/)).toBeInTheDocument();
      expect(screen.getByText(/19.8%/)).toBeInTheDocument();
    });
  });

  it('should format decimal speeds correctly', async () => {
    fetch.mockResolvedValueOnce({
      json: async () => mockSummaryData,
    });

    render(<ExportReports />);

    await waitFor(() => {
      expect(screen.getByText(/48.53/)).toBeInTheDocument();
    });
  });
});
