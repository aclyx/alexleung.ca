"use client";

import { useState } from "react";

import { actionClassNames, fieldClassNames } from "@/components/controlStyles";
import { trackNewsletterSubscribe } from "@/lib/analytics";

const DEFAULT_FOLLOW_IT_ACTION =
  "https://api.follow.it/subscription-form/RkY1QllwUjBPUEZhSnNWMnZQVjdlK2tMZWtJOWRrVGlma0xlT09iU0pIUWtPWjVVMWVucTE1WWdNYjZIckhoWGwzTy9yME5WNjJaQUxyUG5oclg2VC9Td2FIRGl5aWZZL3JheTB0UTdHOFZMaXJDV1FXcGlham5lSlFXc013NGl8bTM1Qkt0b1VwU0RNS1Z1Y1EzU0dnUkt1NjFOQ0FBd01wbW5RTFB2dHFHVT0=/8";

type FollowItSubscribeFormProps = {
  className?: string;
  compact?: boolean;
  title?: string;
  idPrefix?: string;
  description?: string;
  note?: string;
  placeholder?: string;
  buttonLabel?: string;
  action?: string;
  analyticsPlacement?: string;
  headingLevel?: "h2" | "h3";
};

export function FollowItSubscribeForm({
  className = "",
  compact = false,
  idPrefix = "",
  title = "Get new posts by email",
  description,
  note = "Follow.it sends the emails and includes an unsubscribe link.",
  placeholder = "Enter your email",
  buttonLabel = "Subscribe",
  action = DEFAULT_FOLLOW_IT_ACTION,
  analyticsPlacement = "newsletter_form",
  headingLevel = "h2",
}: FollowItSubscribeFormProps) {
  const [isSubmitting, setIsSubmitting] = useState(false);
  const Heading = headingLevel;
  const buttonClassName = actionClassNames({
    className: `w-full ${compact ? "" : "sm:min-w-40"} sm:w-auto ${isSubmitting ? "cursor-progress opacity-90" : "cursor-pointer"}`,
  });

  return (
    <section
      aria-labelledby={idPrefix + "follow-it-subscribe-title"}
      className={`${compact ? "" : "border-t border-line pt-6"} ${className}`.trim()}
    >
      <div className="max-w-[650px]">
        <header>
          <Heading
            id={idPrefix + "follow-it-subscribe-title"}
            className="text-editorial-heading text-ink"
          >
            {title}
          </Heading>
          {description ? (
            <p className="text-body-sm mt-2 text-muted">{description}</p>
          ) : null}
        </header>

        <form
          action={action}
          method="post"
          className={`mt-4 flex flex-col sm:flex-row ${compact ? "max-w-[500px] gap-2" : "gap-3"}`}
          aria-busy={isSubmitting}
          onSubmit={() => {
            trackNewsletterSubscribe(analyticsPlacement);
            setIsSubmitting(true);
          }}
        >
          <label htmlFor={idPrefix + "follow-it-email"} className="sr-only">
            Email address
          </label>
          <input
            id={idPrefix + "follow-it-email"}
            type="email"
            name="email"
            required
            autoComplete="email"
            placeholder={placeholder}
            readOnly={isSubmitting}
            className={fieldClassNames({ className: "min-w-0 sm:flex-1" })}
          />
          <button
            type="submit"
            aria-disabled={isSubmitting}
            className={buttonClassName}
          >
            {isSubmitting ? "Subscribing..." : buttonLabel}
          </button>
        </form>
        {note ? (
          <p className={`mt-3 text-muted ${compact ? "text-sm" : "text-xs"}`}>
            {note}
          </p>
        ) : null}
      </div>
    </section>
  );
}
