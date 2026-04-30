import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach } from "vitest";

const store = new Map<string, string>();
const memoryStorage = {
  getItem: (key: string) => store.get(key) ?? null,
  setItem: (key: string, value: string) => {
    store.set(key, value);
  },
  removeItem: (key: string) => {
    store.delete(key);
  },
  clear: () => {
    store.clear();
  }
};

Object.defineProperty(window, "localStorage", {
  configurable: true,
  value: memoryStorage
});

Object.defineProperty(globalThis, "localStorage", {
  configurable: true,
  value: memoryStorage
});

afterEach(() => {
  cleanup();
});
