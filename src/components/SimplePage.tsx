import type { ReactNode } from "react";
import { FiArrowLeft, FiArrowUpRight } from "react-icons/fi";

import { PageLink } from "./PageLink";

export function RssLink() {
  return (
    <a className="simple-link" href="/feed.xml">
      RSS feed <FiArrowUpRight aria-hidden />
    </a>
  );
}

export function SubscribeLink() {
  return (
    <PageLink href="/contact/#subscribe" className="simple-link">
      Get new posts by email
    </PageLink>
  );
}

export function AllWriting() {
  return (
    <PageLink href="/blog/" className="simple-link">
      <FiArrowLeft aria-hidden />
      All writing
    </PageLink>
  );
}

type SimplePageProps = {
  title: string;
  id: string;
  action?: ReactNode;
  metadata?: ReactNode;
  children: ReactNode;
  backToWriting?: boolean;
  footer?: ReactNode;
};

export function SimplePage({
  title,
  id,
  action,
  metadata,
  children,
  backToWriting,
  footer,
}: SimplePageProps) {
  return (
    <div className="simple-rail pt-7 pb-8 md:pt-11">
      <header className="mb-6 md:mb-8">
        <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-1">
          <h1
            className="text-page-title min-w-0 text-balance [overflow-wrap:anywhere] max-sm:text-[40px]"
            id={id}
          >
            {title}
          </h1>
          {action}
        </div>
        {metadata && (
          <div className="mt-3 text-sm leading-relaxed text-muted md:text-[15px]">
            {metadata}
          </div>
        )}
      </header>
      {children}
      <footer className="mt-8 flex flex-wrap items-center justify-between gap-x-4 border-t border-line pt-2 md:mt-11">
        {backToWriting ? (
          <AllWriting />
        ) : (
          <PageLink href="/" className="simple-link">
            <FiArrowLeft aria-hidden />
            Home
          </PageLink>
        )}
        {footer}
      </footer>
    </div>
  );
}
