import "@testing-library/jest-dom/vitest";

// Polyfill ResizeObserver for Recharts / ReactFlow in jsdom
class ResizeObserverMock {
  observe() {}
  unobserve() {}
  disconnect() {}
}
(globalThis as any).ResizeObserver = ResizeObserverMock;
