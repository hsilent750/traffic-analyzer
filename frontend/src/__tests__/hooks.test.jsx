import { describe, it, expect, beforeEach, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import useTrafficWebSocket from '../useTrafficWebSocket';

// Mock WebSocket
class MockWebSocket {
  constructor(url) {
    this.url = url;
    this.readyState = 1;
    this.onopen = null;
    this.onmessage = null;
    this.onerror = null;
    this.onclose = null;
  }

  send(data) {}
  close() {}
}

global.WebSocket = vi.fn(() => new MockWebSocket('ws://localhost:8000'));

describe('useTrafficWebSocket Hook', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should return initial KPI data', () => {
    const { result } = renderHook(() => useTrafficWebSocket());
    
    expect(result.current.kpis).toBeDefined();
    expect(result.current.kpis.totalVehicles).toBeDefined();
    expect(result.current.kpis.avgSpeed).toBeDefined();
  });

  it('should indicate connection status', () => {
    const { result } = renderHook(() => useTrafficWebSocket());
    
    expect(typeof result.current.isConnected).toBe('boolean');
  });

  it('should have lastUpdate property', () => {
    const { result } = renderHook(() => useTrafficWebSocket());
    
    expect(result.current.lastUpdate).toBeDefined();
  });

  it('should provide refresh function', () => {
    const { result } = renderHook(() => useTrafficWebSocket());
    
    expect(typeof result.current.refresh).toBe('function');
  });

  it('should handle data updates', async () => {
    const { result } = renderHook(() => useTrafficWebSocket());
    
    // Trigger refresh
    result.current.refresh();
    
    await waitFor(() => {
      expect(result.current.kpis).toBeDefined();
    });
  });

  it('should track connection changes', () => {
    const { result } = renderHook(() => useTrafficWebSocket());
    
    const initialState = result.current.isConnected;
    expect(typeof initialState).toBe('boolean');
  });

  it('should return consistent structure', () => {
    const { result } = renderHook(() => useTrafficWebSocket());
    
    const expectedKeys = ['kpis', 'isConnected', 'lastUpdate', 'refresh'];
    expectedKeys.forEach(key => {
      expect(key in result.current).toBe(true);
    });
  });

  it('should have properly typed KPI data', () => {
    const { result } = renderHook(() => useTrafficWebSocket());
    
    expect(typeof result.current.kpis.totalVehicles).toBe('number');
    expect(typeof result.current.kpis.avgSpeed).toBe('number');
    expect(typeof result.current.kpis.roadCount).toBe('number');
  });
});

describe('Format Utilities', () => {
  it('should format large numbers correctly', () => {
    const formatNumber = (num) => {
      return num.toLocaleString();
    };

    expect(formatNumber(23085)).toBe('23,085');
    expect(formatNumber(1000)).toBe('1,000');
    expect(formatNumber(100)).toBe('100');
  });

  it('should format decimal numbers correctly', () => {
    const formatDecimal = (num, decimals = 2) => {
      return parseFloat(num).toFixed(decimals);
    };

    expect(formatDecimal(48.536, 2)).toBe('48.54');
    expect(formatDecimal(48.5, 2)).toBe('48.50');
    expect(formatDecimal(48, 2)).toBe('48.00');
  });

  it('should format percentages correctly', () => {
    const formatPercent = (num, decimals = 1) => {
      return `${parseFloat(num).toFixed(decimals)}%`;
    };

    expect(formatPercent(35.234, 1)).toBe('35.2%');
    expect(formatPercent(45, 1)).toBe('45.0%');
    expect(formatPercent(19.876, 1)).toBe('19.9%');
  });

  it('should determine congestion level', () => {
    const getCongestionLevel = (speed) => {
      if (speed > 60) return 'Low';
      if (speed >= 30) return 'Medium';
      return 'High';
    };

    expect(getCongestionLevel(70)).toBe('Low');
    expect(getCongestionLevel(45)).toBe('Medium');
    expect(getCongestionLevel(20)).toBe('High');
  });

  it('should get color for congestion level', () => {
    const getCongestionColor = (level) => {
      const colors = {
        'Low': '#4CAF50',
        'Medium': '#FFC107',
        'High': '#F44336'
      };
      return colors[level] || '#999';
    };

    expect(getCongestionColor('Low')).toBe('#4CAF50');
    expect(getCongestionColor('Medium')).toBe('#FFC107');
    expect(getCongestionColor('High')).toBe('#F44336');
  });

  it('should format date to readable format', () => {
    const formatDate = (dateString) => {
      const date = new Date(dateString);
      return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      });
    };

    const date = new Date('2024-01-15');
    const formatted = formatDate('2024-01-15');
    expect(formatted).toContain('2024');
    expect(formatted).toContain('15');
  });

  it('should validate email format', () => {
    const isValidEmail = (email) => {
      return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    };

    expect(isValidEmail('user@example.com')).toBe(true);
    expect(isValidEmail('invalid@')).toBe(false);
    expect(isValidEmail('notanemail')).toBe(false);
  });

  it('should validate password strength', () => {
    const isStrongPassword = (password) => {
      return password.length >= 8 &&
             /[A-Z]/.test(password) &&
             /[a-z]/.test(password) &&
             /[0-9]/.test(password);
    };

    expect(isStrongPassword('Weak123')).toBe(true);
    expect(isStrongPassword('weak')).toBe(false);
    expect(isStrongPassword('WEAK123')).toBe(false);
    expect(isStrongPassword('weakpass')).toBe(false);
  });

  it('should truncate long strings', () => {
    const truncate = (str, maxLength = 50) => {
      return str.length > maxLength ? str.substring(0, maxLength) + '...' : str;
    };

    const longText = 'This is a very long text that should be truncated';
    expect(truncate(longText, 20)).toContain('...');
    expect(truncate(longText, 20).length).toBe(23); // 20 + '...'
  });
});
