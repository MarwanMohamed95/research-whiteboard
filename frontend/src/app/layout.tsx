import type { Metadata } from "next";
import type { ReactNode } from "react";

// English only, left to right (NFR-010). No remote fonts: the browser's own fonts are used
// until the bundled local fonts arrive.
export const metadata: Metadata = {
  title: "Research Whiteboard",
  description: "Turn a research article into a narrated whiteboard video on your own computer.",
};

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="en" dir="ltr">
      <body>{children}</body>
    </html>
  );
}
