import { JsonLd } from "react-schemaorg";

import { Metadata } from "next";

import * as schemadts from "schema-dts";

import { FollowItSubscribeForm } from "@/components/FollowItSubscribeForm";
import { JsonLdBreadcrumbs } from "@/components/JsonLdBreadcrumbs";
import { RssLink, SimplePage } from "@/components/SimplePage";
import { buildContactPageSchema, buildPageMetadata } from "@/lib/seo";

import { EmailMe } from "./_components/EmailMe";
import { SocialMediaList } from "./_components/SocialMediaList";

const title = "Contact | Alex Leung";
const description = "Email Alex Leung or follow new writing by email or RSS.";
const path = "/contact";

export const metadata: Metadata = buildPageMetadata({
  title,
  description,
  path,
});

export default function ContactPage() {
  return (
    <>
      <JsonLdBreadcrumbs
        items={[
          { name: "Home", item: "/" },
          { name: "Contact", item: "/contact" },
        ]}
      />
      <JsonLd<schemadts.ContactPage>
        item={buildContactPageSchema({
          path,
          title,
          description,
        })}
      />

      <SimplePage title="Contact" id="contact" footer={<RssLink />}>
        <div className="max-w-[665px] space-y-6">
          <div>
            <h2 className="text-editorial-heading">Email</h2>
            <EmailMe copyLabel="Copy email" />
          </div>
          <SocialMediaList />
          <div id="subscribe">
            <FollowItSubscribeForm analyticsPlacement="contact_page" compact />
          </div>
        </div>
      </SimplePage>
    </>
  );
}
