import fs from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { translations } from "../i18n/translations";

describe("MINDTRACE i18n & Localization Coverage", () => {
  it("contains identical non-empty keys in English and Arabic", () => {
    const enKeys = Object.keys(translations.en).sort();
    const arKeys = Object.keys(translations.ar).sort();
    expect(enKeys).toEqual(arKeys);
    for (const k of enKeys) {
      expect(translations.en[k].trim().length).toBeGreaterThan(0);
      expect(translations.ar[k].trim().length).toBeGreaterThan(0);
    }
  });

  it("uses translation helper t() across all 14 pages", () => {
    const pagesDir = path.resolve(__dirname, "../pages");
    const files = fs.readdirSync(pagesDir).filter((f) => f.endsWith(".tsx"));
    expect(files.length).toBe(14);
    for (const file of files) {
      const content = fs.readFileSync(path.join(pagesDir, file), "utf-8");
      expect(content).toContain("t(");
    }
  });
});
