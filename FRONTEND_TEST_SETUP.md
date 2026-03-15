# Frontend Package.json Configuration Guide

## Required Dependencies

Add these to your `package.json` under `devDependencies`:

```json
{
  "devDependencies": {
    "vitest": "^0.34.6",
    "@vitest/ui": "^0.34.6",
    "@testing-library/react": "^14.0.0",
    "@testing-library/jest-dom": "^6.1.4",
    "@testing-library/user-event": "^14.5.1",
    "@vitest/coverage-v8": "^0.34.6",
    "jsdom": "^22.1.0",
    "recharts": "^2.10.0"
  }
}
```

## Installation Command

```bash
npm install -D vitest @vitest/ui @testing-library/react @testing-library/jest-dom @testing-library/user-event @vitest/coverage-v8 jsdom
```

## Test Scripts to Add

Add these scripts to your `package.json`:

```json
{
  "scripts": {
    "test": "vitest",
    "test:watch": "vitest --watch",
    "test:ui": "vitest --ui",
    "test:run": "vitest --run",
    "test:coverage": "vitest --run --coverage",
    "test:debug": "vitest --inspect-brk --inspect --single-thread"
  }
}
```

## Current Frontend Dependencies

Your project already has:
- React 18.x
- React Router v6
- Recharts (for charts)
- Leaflet (for maps)
- Vite (for building)

## Configuration Files

The following configuration files have been created:

1. **vitest.config.js** - Main test configuration
   - Sets up jsdom environment
   - Configures coverage reporting
   - Sets test timeout to 10 seconds
   - Defines coverage thresholds (75% target)

2. **src/__tests__/setup.js** - Test setup file
   - Mocks localStorage/sessionStorage
   - Mocks WebSocket
   - Mocks window.matchMedia
   - Cleans up after each test
   - Suppresses console warnings

## Test Files Structure

```
src/__tests__/
├── setup.js                    # Test setup and mocks
├── SETUP.md                    # Setup documentation
├── __init__.py                 # Package marker
├── AlertBanner.test.jsx        # Alert component tests (8 tests)
├── Dashboard.test.jsx          # Dashboard component tests (10 tests)
├── AnalyticsPage.test.jsx      # Analytics page tests (12 tests)
├── ExportReports.test.jsx      # Export reports tests (12 tests)
└── hooks.test.jsx              # Hooks and utilities tests (24 tests)

Total: 66 test cases
```

## Running Tests

### Development Mode (Watch)
```bash
npm test
# Tests re-run when files change
```

### Single Run (CI Mode)
```bash
npm run test:run
# Runs tests once and exits
```

### With Coverage Report
```bash
npm run test:coverage
# Generates coverage in ./coverage directory
```

### UI Mode (Interactive)
```bash
npm run test:ui
# Opens web-based test runner UI
```

### Debug Mode
```bash
npm run test:debug
# Allows debugging with node inspector
```

## Testing Best Practices Used

1. **Component Mocking**
   - External components (maps, charts) are mocked
   - Prevents complex dependencies in tests
   - Speeds up test execution

2. **API Mocking**
   - Fetch is mocked in all tests
   - WebSocket is mocked with controlled responses
   - Allows testing error scenarios

3. **User Interaction Testing**
   - Uses @testing-library/user-event
   - Tests real user behavior (clicks, typing)
   - Avoids testing implementation details

4. **Responsive Design Testing**
   - Tests check for responsive classes
   - Mobile-first approach validated
   - Breakpoint-specific rules verified

5. **Accessibility Testing**
   - Uses semantic HTML (role, text content)
   - Tests keyboard navigation
   - Ensures proper ARIA attributes

## Coverage Thresholds

Target coverage minimums:
- **Lines**: 75%
- **Functions**: 75%
- **Branches**: 70%
- **Statements**: 75%

View detailed coverage:
```bash
npm run test:coverage
open coverage/index.html
```

## Troubleshooting

### Module not found errors
```
Check that vite.config.js has correct alias settings
Make sure import paths match actual file locations
```

### WebSocket connection errors
```
WebSocket is mocked in setup.js
Ensure tests don't try to connect to real servers
```

### Timeout errors
```
Increase timeout in vitest.config.js
Check for infinite loops or unresolved promises
```

### Mock not working
```
Verify mock is defined before component render
Use vi.clearAllMocks() between tests
Check mock path matches import statement
```

## Continuous Integration

These tests are ready for CI/CD pipelines:

```yaml
# GitHub Actions example
- run: npm ci
- run: npm run test:run -- --coverage
- run: npm run test:run -- --reporter=json > test-results.json
```

## Next Steps

1. Install dependencies: `npm install -D vitest @testing-library/react ...`
2. Run tests: `npm test`
3. Check coverage: `npm run test:coverage`
4. Set up CI/CD pipeline to run tests on push
5. Monitor test results in pipeline

## Additional Resources

- Vitest Documentation: https://vitest.dev/
- React Testing Library: https://testing-library.com/react
- Vitest UI: https://vitest.dev/gui.html
- Coverage Reports: https://v8.dev/docs/coverage
