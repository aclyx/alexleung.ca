import { CSSProperties, ReactNode } from "react";

import Link from "next/link";

import { chipClassName } from "@/components/controlStyles";

type TagProps = {
  children: ReactNode;
  className?: string;
  href: string;
  style?: CSSProperties;
};

export function Tag({ children, className = "", href, style }: TagProps) {
  return (
    <Link
      href={href}
      style={style}
      className={chipClassName(
        `border-accent-link/25 bg-accent-secondary-soft/70 text-accent-link transition-colors hover:border-accent-link/50 hover:bg-accent-secondary-soft hover:text-accent-link-hover ${className}`
      )}
    >
      {children}
    </Link>
  );
}
