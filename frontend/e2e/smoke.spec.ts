import { expect, test } from "@playwright/test";

test("the static export loads, in English and left to right, with no remote requests", async ({
  page,
  baseURL,
}) => {
  const remoteRequests: string[] = [];
  page.on("request", (request) => {
    if (!request.url().startsWith(`${baseURL}/`)) {
      remoteRequests.push(request.url());
    }
  });

  await page.goto("/");

  await expect(page.locator("html")).toHaveAttribute("lang", "en");
  await expect(page.locator("html")).toHaveAttribute("dir", "ltr");
  await expect(page.getByRole("heading", { level: 1, name: "Research Whiteboard" })).toBeVisible();
  expect(remoteRequests).toEqual([]);
});
