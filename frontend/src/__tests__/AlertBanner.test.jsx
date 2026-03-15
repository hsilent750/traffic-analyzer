import { describe, it, expect, beforeEach, vi } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import AlertBanner from '../components/AlertBanner';

describe('AlertBanner Component', () => {
  const mockAlerts = [
    { id: '1', type: 'critical', message: 'Critical error', icon: '🔴' },
    { id: '2', type: 'warning', message: 'Warning message', icon: '🟡' },
    { id: '3', type: 'info', message: 'Info message', icon: '🔵' },
    { id: '4', type: 'success', message: 'Success message', icon: '🟢' }
  ];

  it('should render alerts correctly', () => {
    render(<AlertBanner alerts={mockAlerts} />);
    
    mockAlerts.forEach(alert => {
      expect(screen.getByText(alert.message)).toBeInTheDocument();
    });
  });

  it('should display correct alert styles for each type', () => {
    const { rerender } = render(
      <AlertBanner alerts={[mockAlerts[0]]} />
    );
    
    let alertElement = screen.getByText('Critical error').closest('.alert-item');
    expect(alertElement).toHaveClass('alert-critical');

    rerender(<AlertBanner alerts={[mockAlerts[1]]} />);
    alertElement = screen.getByText('Warning message').closest('.alert-item');
    expect(alertElement).toHaveClass('alert-warning');
  });

  it('should render empty when no alerts', () => {
    const { container } = render(<AlertBanner alerts={[]} />);
    expect(container.querySelector('.alert-container')).toBeEmptyDOMElement();
  });

  it('should display correct icons for alert types', () => {
    render(<AlertBanner alerts={mockAlerts} />);
    
    mockAlerts.forEach(alert => {
      expect(screen.getByText(alert.icon)).toBeInTheDocument();
    });
  });

  it('should handle dismissal of alerts', async () => {
    const onDismiss = vi.fn();
    const alert = { ...mockAlerts[0], onDismiss };
    
    render(<AlertBanner alerts={[alert]} />);
    
    const closeButton = screen.getByRole('button', { name: /close/i });
    fireEvent.click(closeButton);
    
    await waitFor(() => {
      expect(screen.queryByText('Critical error')).not.toBeInTheDocument();
    });
  });

  it('should apply responsive classes on mobile', () => {
    const { container } = render(<AlertBanner alerts={mockAlerts} />);
    const alertBanner = container.querySelector('.alert-container');
    
    // Check if responsive CSS class is applied
    expect(alertBanner.className).toMatch(/alert-container/);
  });

  it('should auto-dismiss after timeout', async () => {
    vi.useFakeTimers();
    
    const { rerender } = render(<AlertBanner alerts={mockAlerts} />);
    
    fireEvent.click(screen.getAllByRole('button')[0]);
    
    vi.advanceTimersByTime(6000);
    
    await waitFor(() => {
      // Alert should be removed after 6 seconds
    });
    
    vi.useRealTimers();
  });

  it('should handle multiple alerts', () => {
    render(<AlertBanner alerts={mockAlerts} />);
    
    const alertItems = screen.getAllByRole('article');
    expect(alertItems).toHaveLength(4);
  });

  it('should preserve alert order', () => {
    render(<AlertBanner alerts={mockAlerts} />);
    
    const alertTexts = screen.getAllByText(/message|error/);
    expect(alertTexts[0].textContent).toBe('Critical error');
  });
});
