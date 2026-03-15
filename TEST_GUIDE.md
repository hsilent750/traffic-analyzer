# Unit Tests Documentation

## Overview

This project includes comprehensive unit tests for both backend (FastAPI) and frontend (React) components.

### Test Statistics

- **Backend Tests**: 40+ test cases covering:
  - Authentication and authorization
  - Traffic endpoints (roads, records, KPIs)
  - Data export functionality
  - Input validation
  - Security features
  - Congestion calculations
  - Error handling

- **Frontend Tests**: 35+ test cases covering:
  - Component rendering (AlertBanner, Dashboard, AnalyticsPage, ExportReports)
  - State management
  - Data loading and error handling
  - User interactions (clicks, form inputs)
  - Responsive design
  - Custom hooks (useTrafficWebSocket)
  - Utility functions

---

## Backend Testing (Python/Pytest)

### Setup

```bash
# Navigate to backend
cd backend

# Install dependencies
pip install pytest pytest-asyncio httpx

# (Optional) Install coverage for code coverage reports
pip install pytest-cov
```

### Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_api.py

# Run specific test class
pytest tests/test_api.py::TestAuthentication

# Run specific test function
pytest tests/test_api.py::TestAuthentication::test_register_user

# Run tests matching a pattern
pytest -k "test_auth" -v

# Run with coverage report
pytest --cov=app --cov-report=html

# Run tests marked as 'unit'
pytest -m unit

# Run tests marked as 'integration'
pytest -m integration
```

### Test Structure

**Backend test files:**
- `tests/test_api.py` - Main API endpoint tests (47 tests)
- `tests/test_traffic_router.py` - Traffic analytics and export tests (16 tests)
- `tests/test_auth.py` - Authentication and security tests (24 tests)
- `conftest.py` - Pytest fixtures and configuration

### Key Test Areas

#### Authentication Tests (`test_auth.py`)
- User registration and login
- JWT token generation and validation
- Password strength validation
- Email format validation
- Role-based access control (RBAC)
- Session management
- CORS and security headers

#### API Tests (`test_api.py`)
- Getting all roads
- Creating new roads
- Adding traffic records
- KPI summary endpoint
- Hourly analytics
- Data seeding
- Congestion calculations
- Input validation
- Error handling

#### Traffic Router Tests (`test_traffic_router.py`)
- Hourly aggregation structure
- Speed percentile calculations
- Congestion distribution
- Vehicle count validation
- Speed validation
- Date range validation
- Large dataset processing
- CSV/JSON export format

### Expected Test Results

```bash
$ pytest -v
tests/test_api.py::TestAuthentication::test_root_endpoint PASSED
tests/test_api.py::TestAuthentication::test_register_user PASSED
tests/test_api.py::TestAuthentication::test_login_user PASSED
tests/test_api.py::TestTrafficEndpoints::test_get_roads PASSED
tests/test_api.py::TestTrafficEndpoints::test_create_road PASSED
tests/test_traffic_router.py::TestTrafficAnalytics::test_hourly_aggregation PASSED
tests/test_auth.py::TestPasswordSecurity::test_password_complexity PASSED

======================== 87 passed in 2.34s ========================
```

---

## Frontend Testing (React/Vitest)

### Setup

```bash
# Navigate to frontend
cd frontend

# Install dependencies
npm install

# Install testing libraries
npm install -D vitest @vitest/ui
npm install -D @testing-library/react @testing-library/jest-dom @testing-library/user-event
npm install -D jsdom

# (Optional) Install coverage
npm install -D @vitest/coverage-v8
```

### Running Tests

```bash
# Run all tests
npm test

# Run tests in watch mode
npm run test:watch

# Run tests with UI
npm run test:ui

# Run specific test file
npm test -- AlertBanner.test.jsx

# Run tests matching pattern
npm test -- --grep "Dashboard"

# Run with coverage
npm test -- --coverage

# Run specific test
npm test -- Dashboard.test.jsx -t "should render dashboard"

# Run tests in single run mode (CI mode)
npm test -- --run
```

### Test Structure

**Frontend test files:**
- `src/__tests__/AlertBanner.test.jsx` - Alert/toast notifications (8 tests)
- `src/__tests__/Dashboard.test.jsx` - Main dashboard component (10 tests)
- `src/__tests__/AnalyticsPage.test.jsx` - Analytics dashboard (12 tests)
- `src/__tests__/ExportReports.test.jsx` - Report export functionality (12 tests)
- `src/__tests__/hooks.test.jsx` - Custom hooks and utilities (24 tests)
- `src/__tests__/SETUP.md` - Test configuration guide

### Key Test Areas

#### Alert Banner (`AlertBanner.test.jsx`)
- Component rendering with alerts
- Alert type styling (critical, warning, info, success)
- Icon display
- Alert dismissal
- Auto-dismiss timeout
- Responsive design
- Multiple alerts handling

#### Dashboard (`Dashboard.test.jsx`)
- KPI card display and formatting
- Connection status
- Map component rendering
- Export reports integration
- Alert banner integration
- Responsive layout
- Data loading states

#### Analytics Page (`AnalyticsPage.test.jsx`)
- Four chart types (line, bar, area, pie)
- Date range filtering
- Data loading
- Error handling
- Responsive container
- Chart axes and legends
- Tooltip display

#### Export Reports (`ExportReports.test.jsx`)
- Summary statistics display
- Number formatting with commas
- Decimal formatting
- Percentage formatting
- CSV export functionality
- PDF print functionality
- Congestion statistics
- Speed range display

#### Hooks & Utilities (`hooks.test.jsx`)
- WebSocket hook initialization
- Connection status tracking
- Data refresh functionality
- Number formatting
- Decimal formatting
- Percentage formatting
- Congestion level determination
- Color mapping
- Email validation
- Password validation
- Date formatting

### Expected Test Results

```bash
$ npm test
 ✓ src/__tests__/AlertBanner.test.jsx (8 tests) 45ms
 ✓ src/__tests__/Dashboard.test.jsx (10 tests) 52ms
 ✓ src/__tests__/AnalyticsPage.test.jsx (12 tests) 48ms
 ✓ src/__tests__/ExportReports.test.jsx (12 tests) 38ms
 ✓ src/__tests__/hooks.test.jsx (24 tests) 55ms

Test Files  5 passed (5)
     Tests  66 passed (66)
```

---

## Continuous Integration

### GitHub Actions (Example)

Create `.github/workflows/tests.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install -r backend/requirements.txt
      - run: pytest backend/tests/ -v --cov

  frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      - run: npm ci
      - run: npm test -- --run --coverage
```

---

## Test Coverage

### Backend Coverage Target

- Unit Tests: 75%+ coverage
- Integration Tests: Critical paths covered
- Security Tests: All auth endpoints covered

Generate coverage report:
```bash
pytest --cov=app --cov-report=html
# Open htmlcov/index.html in browser
```

### Frontend Coverage Target

- Component Coverage: 80%+ of critical components
- Hook Coverage: 100% of custom hooks
- Utility Coverage: 100% of utility functions

Generate coverage report:
```bash
npm test -- --coverage
# Open coverage/index.html in browser
```

---

## Common Issues & Solutions

### Backend Issues

**Issue: ModuleNotFoundError: No module named 'app'**
```bash
Solution: Run pytest from backend directory or add to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:/path/to/backend"
```

**Issue: AsyncIO event loop errors**
```bash
Solution: Ensure pytest-asyncio is installed and conftest.py is configured
pip install pytest-asyncio
```

**Issue: MongoDB connection failures**
```bash
Solution: Ensure MongoDB is running or use mocked database
mongod  # Start MongoDB
```

### Frontend Issues

**Issue: Tests hang or timeout**
```bash
Solution: Increase test timeout or check for infinite loops
npm test -- --testTimeout=10000
```

**Issue: WebSocket mock errors**
```bash
Solution: Ensure mock is defined in test setup
Check SETUP.md for proper mock configuration
```

**Issue: Module not found errors**
```bash
Solution: Check vite.config.js alias configuration
Verify import paths match alias settings
```

---

## Best Practices

### Backend Testing
1. Use fixtures for common setup
2. Mock external API calls
3. Test both happy path and error cases
4. Use descriptive test names
5. Organize tests by feature/module
6. Test database interactions separately
7. Use markers for test categorization

### Frontend Testing
1. Mock external dependencies (API, WebSocket)
2. Test user interactions, not implementation
3. Avoid testing implementation details
4. Use data-testid for element selection
5. Test component composition
6. Keep tests isolated and independent
7. Mock browser APIs (localStorage, fetch)

### General Best Practices
1. Write tests as you write code
2. Keep tests fast (target < 1 second per test)
3. Use meaningful assertion messages
4. Don't mix unit and integration tests
5. Run tests before committing
6. Maintain test coverage above 75%
7. Document test expectations

---

## Debugging Tests

### Backend Debugging
```bash
# Run with print statements
pytest -v -s

# Run with debugger
pytest --pdb

# Run single test with debugger
pytest tests/test_api.py::TestAuthentication::test_register_user --pdb
```

### Frontend Debugging
```bash
# Run with debug output
npm test -- --reporter=verbose

# Run in UI mode for interactive debugging
npm run test:ui

# Run specific test with output
npm test -- --reporter=verbose --grep "Dashboard"
```

---

## Test Maintenance

### Updating Tests
- When adding new features, add corresponding tests first
- Update existing tests when changing functionality
- Keep test data realistic and relevant

### Removing Tests
- Only remove tests when feature is removed
- Document why test was removed
- Update test documentation

### Running Tests Locally Before Push
```bash
# Backend
cd backend && pytest -v && cd ..

# Frontend
npm test -- --run

# Both
npm run test:all  # If npm script configured
```

---

## Report Generation

### HTML Coverage Report (Backend)
```bash
pytest --cov=app --cov-report=html
open htmlcov/index.html
```

### HTML Coverage Report (Frontend)
```bash
npm test -- --coverage
open coverage/index.html
```

### JUnit XML Report (CI Integration)
```bash
pytest --junit-xml=test-results.xml
```

---

**Total Test Cases: 75+**
- Backend: 40+ tests
- Frontend: 35+ tests
- Coverage Target: 75%+
- Estimated Runtime: < 5 seconds
