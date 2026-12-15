import { PropsWithChildren } from "react";
import { JsonLd } from "react-schemaorg";

import type { Metadata, Viewport } from "next";

import Footer from "@/components/Footer";
import Header from "@/components/Header";
import { SiteLinkAnalytics } from "@/components/SiteLinkAnalytics";
import { BASE_URL } from "@/constants";
import { buildCatalog } from "@/features/desktop/catalog";
import { SiteView, TopLevelAnalytics } from "@/features/desktop/SiteView";
import {
  buildPersonSchema,
  buildSiteNavigationSchema,
  buildWebsiteSchema,
} from "@/lib/seo";

import "./globals.css";

const title = "Alex Leung | Software Engineer and Writer";
const description =
  "Alex Leung's personal website, with his writing, a Now page, and a handful of browser tools.";

const googleAnalyticsId =
  process.env.NEXT_PUBLIC_ENABLE_ANALYTICS === "true"
    ? "G-KJXZVT8X1E"
    : undefined;

export const metadata: Metadata = {
  title: title,
  description: description,
  authors: [{ name: "Alex Leung" }],
  creator: "Alex Leung",
  publisher: "Alex Leung",
  metadataBase: new URL(BASE_URL),
  alternates: {
    types: {
      "application/rss+xml": [
        {
          url: "/feed.xml",
          title: "Alex Leung's Writing RSS Feed",
        },
      ],
    },
  },
  openGraph: {
    title: title,
    description: description,
    type: "website",
    url: BASE_URL,
    siteName: "Alex Leung",
    locale: "en_CA",
    images: [
      {
        url: "/assets/alex_vibing.webp",
        width: 1536,
        height: 1024,
        alt: "Alex Leung in an art studio",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: title,
    description: description,
    images: [
      {
        url: "/assets/alex_vibing.webp",
        alt: "Alex Leung in an art studio",
      },
    ],
  },
  manifest: "/manifest.json",
  icons: {
    icon: [
      {
        url: "/assets/desktop/favicon.svg",
        type: "image/svg+xml",
        sizes: "any",
        media: "(prefers-color-scheme: light)",
      },
      {
        url: "/assets/desktop/favicon-dark.svg",
        type: "image/svg+xml",
        sizes: "any",
        media: "(prefers-color-scheme: dark)",
      },
    ],
    apple: "/apple-icon.png",
  },
  appleWebApp: {
    title: "Alex Leung",
  },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: "#faf9f5",
  colorScheme: "light",
};

export default function RootLayout({ children }: PropsWithChildren) {
  return (
    <html lang="en" data-scroll-behavior="smooth">
      <body className="flex min-h-screen flex-col font-sans">
        <a
          href="#main-content"
          className="sr-only focus:not-sr-only focus:fixed focus:left-4 focus:top-4 focus:z-[60] focus:inline-flex focus:min-h-11 focus:items-center focus:rounded-md focus:bg-surface focus:px-4 focus:py-2 focus:font-semibold focus:text-ink focus:outline-none focus:ring-2 focus:ring-accent-link focus:ring-offset-2 focus:ring-offset-paper"
        >
          Skip to main content
        </a>
        <SiteView catalog={buildCatalog()}>
          <Header />
          <main id="main-content" tabIndex={-1} className="flex grow flex-col">
            {children}
          </main>
          <Footer />
        </SiteView>
        <SiteLinkAnalytics />
        <JsonLd item={buildPersonSchema()} />
        <JsonLd item={buildWebsiteSchema({ description })} />
        <JsonLd item={buildSiteNavigationSchema()} />
        {googleAnalyticsId ? (
          <TopLevelAnalytics gaId={googleAnalyticsId} />
        ) : null}
      </body>
    </html>
  );
}
