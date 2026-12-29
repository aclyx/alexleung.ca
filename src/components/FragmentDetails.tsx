"use client";

import { useEffect, useRef, type PropsWithChildren } from "react";

// Some browsers don't expand a closed disclosure for a fragment inside it.
export function FragmentDetails({ children }: PropsWithChildren) {
  const ref = useRef<HTMLDetailsElement>(null);
  useEffect(() => {
    function revealTarget() {
      const details = ref.current;
      const target = document.getElementById(location.hash.slice(1));
      if (details && !details.open && target && details.contains(target)) {
        details.open = true;
        target.scrollIntoView();
      }
    }
    revealTarget();
    window.addEventListener("hashchange", revealTarget);
    return () => window.removeEventListener("hashchange", revealTarget);
  }, []);
  return (
    <details ref={ref} className="group">
      {children}
    </details>
  );
}
