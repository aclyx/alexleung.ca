import { usePathname } from "next/navigation";

import { Icon } from "@/features/desktop/Icon";

import { PageLink } from "./PageLink";

export default function Header({ openDesktop }: { openDesktop?: () => void }) {
  const path = usePathname();
  const watch = /^\/experimental\/moonwatch(?:\/|$)/.test(path);
  const wide = path.startsWith("/experimental/");
  return (
    <header className={wide ? "section-center simple-header" : "simple-rail"}>
      <div className="flex min-h-[62px] items-center justify-between gap-2 border-b border-line md:min-h-[83px]">
        <PageLink
          href="/"
          className="inline-flex min-h-11 items-center gap-2 font-mono text-[13px] tracking-tight hover:underline md:gap-2.5 md:text-sm"
        >
          <img
            src="/assets/desktop/favicon.svg"
            width="18"
            height="18"
            alt=""
          />
          alexleung.ca
        </PageLink>
        {openDesktop && !watch && (
          <button type="button" className="simple-link" onClick={openDesktop}>
            <Icon name="mac" size={21} />
            Open Desktop
          </button>
        )}
      </div>
    </header>
  );
}
