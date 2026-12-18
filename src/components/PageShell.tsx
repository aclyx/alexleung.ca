import { ReactNode } from "react";

import {
  ResponsiveContainer,
  type ContainerVariant,
} from "@/components/ResponsiveContainer";

type PageShellProps = {
  children: ReactNode;
  title: string;
  titleId?: string;
  eyebrow?: ReactNode;
  description?: ReactNode;
  metadata?: ReactNode;
  headerRail?: ContainerVariant;
};

export function PageShell({
  children,
  title,
  titleId,
  eyebrow,
  description,
  metadata,
  headerRail = "content",
}: PageShellProps) {
  return (
    <div className="page-shell pt-8 pb-16 md:pt-11 md:pb-24">
      <ResponsiveContainer
        element="header"
        variant={headerRail}
        className="mb-8 md:mb-10"
      >
        <div className="max-w-4xl">
          {eyebrow ? <p className="text-eyebrow mb-3">{eyebrow}</p> : null}
          <h1 id={titleId} className="text-page-title">
            {title}
          </h1>
          {description ? (
            <p className="text-body-lg mt-4 max-w-2xl leading-relaxed text-muted">
              {description}
            </p>
          ) : null}
          {metadata ? (
            <div className="text-body-sm mt-4 text-muted">{metadata}</div>
          ) : null}
        </div>
      </ResponsiveContainer>
      {children}
    </div>
  );
}
