"""
Frontend Jest/React Testing Library Setup
Creates test utilities and fixtures for React components
"""

# This file documents the testing setup for frontend

TEST_SETUP = """
// vitest.config.js or jest.config.js
import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';
import path from 'path';

export default defineConfig({
  plugins: [react()],
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: ['./src/__tests__/setup.js'],
    coverage: {
      provider: 'v8',
      reporter: ['text', 'json', 'html'],
      exclude: ['node_modules/', 'src/__tests__/']
    }
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
});
"""

TESTING_LIBRARY_SETUP = """
// src/__tests__/setup.js
import { expect, afterEach, vi } from 'vitest';
import { cleanup } from '@testing-library/react';

// Cleanup after each test
afterEach(() => {
  cleanup();
});

// Mock window.matchMedia
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: vi.fn().mockImplementation(query => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: vi.fn(),
    removeListener: vi.fn(),
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
    dispatchEvent: vi.fn(),
  })),
});

// Mock localStorage
const localStorageMock = {
  getItem: vi.fn(),
  setItem: vi.fn(),
  removeItem: vi.fn(),
  clear: vi.fn(),
};
global.localStorage = localStorageMock;

// Mock WebSocket
class WebSocketMock {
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

global.WebSocket = WebSocketMock;
"""

print("Frontend testing setup is configured with:")
print("- Vitest as test runner")
print("- React Testing Library for component testing")
print("- jsdom for DOM simulation")
print("- Code coverage reporting")
print("\nInstall dependencies:")
print("npm install -D vitest @vitest/ui")
print("npm install -D @testing-library/react @testing-library/jest-dom @testing-library/user-event")
print("npm install -D jsdom")
