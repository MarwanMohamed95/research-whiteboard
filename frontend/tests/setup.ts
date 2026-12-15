import { cleanup } from "@testing-library/react";
import { afterEach } from "vitest";

// Unmount anything rendered with Testing Library after each test.
afterEach(() => {
  cleanup();
});
