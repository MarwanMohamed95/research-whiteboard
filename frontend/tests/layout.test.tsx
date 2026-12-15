import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";

import RootLayout from "../src/app/layout";

function renderLayout(): Document {
  const markup = renderToStaticMarkup(
    <RootLayout>
      <p>content</p>
    </RootLayout>,
  );
  return new DOMParser().parseFromString(`<!DOCTYPE html>${markup}`, "text/html");
}

describe("root layout", () => {
  it('renders <html lang="en" dir="ltr">', () => {
    const doc = renderLayout();
    expect(doc.documentElement.getAttribute("lang")).toBe("en");
    expect(doc.documentElement.getAttribute("dir")).toBe("ltr");
  });

  it("renders its children inside <body>", () => {
    const doc = renderLayout();
    expect(doc.body.textContent).toContain("content");
  });

  it("references no remote resources (no remote fonts)", () => {
    const markup = renderToStaticMarkup(
      <RootLayout>
        <p>content</p>
      </RootLayout>,
    );
    expect(markup).not.toMatch(/https?:\/\//);
  });
});
