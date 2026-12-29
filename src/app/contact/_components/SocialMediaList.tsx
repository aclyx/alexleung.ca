import { FiArrowUpRight } from "react-icons/fi";

import { TrackedSocialLink } from "@/components/TrackedSocialLink";
import { data as profiles } from "@/constants/socialLinks";

export function SocialMediaList() {
  return (
    <nav aria-label="Profiles">
      <h2 className="text-editorial-heading">Profiles</h2>
      <div className="flex flex-wrap gap-x-6">
        {profiles.map(({ id, url, label }) => (
          <TrackedSocialLink
            key={id}
            href={url}
            label={label}
            analyticsPlacement="contact_page"
            className="simple-link gap-0.5 text-[17px] underline decoration-accent-link/40 underline-offset-4"
            rel="noopener noreferrer me"
          >
            {label.replace(" Profile", "").replace("X (Twitter)", "X")}{" "}
            <FiArrowUpRight aria-hidden />
          </TrackedSocialLink>
        ))}
      </div>
    </nav>
  );
}
