import ExternalLink from "@/components/ExternalLink";
import { PageShell } from "@/components/PageShell";
import { ResponsiveContainer } from "@/components/ResponsiveContainer";
import { getBrowserToolShareImages } from "@/constants/browserTools";
import { buildPageMetadata } from "@/lib/seo";

import { BackToWatch } from "./BackToWatch";

export const metadata = buildPageMetadata({
  title: "Omega Speedmaster Professional model notes | Alex Leung",
  path: "/experimental/moonwatch/notes/",
  description:
    "How photographs and recordings of Omega’s calibre 3861 changed the 3D model, from the fit of the hands to the speed of the chronograph reset.",
  images: getBrowserToolShareImages("moonwatch"),
});

const changes = [
  {
    versions: "68–71",
    title: "Reset speed and balance clearance",
    text: "In one recording, the chronograph hand reached zero between two frames 33 milliseconds apart. I shortened the return and made it possible to press Reset again at zero. I also narrowed the edge of the bridge that passes over the balance rim.",
  },
  {
    versions: "59–67",
    title: "What the pushers move",
    text: "I redrew the pawl and the spring under the operating lever. Under the dial, the lower pusher now takes up the gap before it pushes the hour reset slide. The hammer pushes the slide back when the button returns.",
  },
  {
    versions: "45–58",
    title: "Both sides of the train bridge",
    text: "Service photos showed one broad, flat bridge where I had modeled a raised center. I removed the step, opened the missing holes and lined up the screw seats on both faces. The underside now has recesses for the winding mechanism.",
  },
  {
    versions: "31–44",
    title: "The reset fork and the balance",
    text: "I tracked the reset hammer through Start and Stop. The edge I had taken for part of the hammer stayed still. I opened the fork around the guide screw and aligned its two tips with the heart cams. I also corrected which wheels pass above the balance.",
  },
  {
    versions: "16–30",
    title: "Resetting the hour counter",
    text: "The hammer on the back resets the chronograph seconds and minutes. I added bearings for the separate hour hammer under the dial and traced its slide back to the lower pusher. I also fitted the mainspring inside the open barrel.",
  },
  {
    versions: "2–15",
    title: "Hands, pushers and winding",
    text: "I bent the tips of the two long hands toward the dial, cut seats for the pushers and added the supports for the click that keeps the ratchet from turning backward as you wind the watch.",
  },
];

export default function Page() {
  return (
    <PageShell
      title="Model notes"
      eyebrow="Omega Speedmaster Professional"
      metadata={<BackToWatch />}
    >
      <ResponsiveContainer>
        <div className="text-body max-w-[68ch]">
          <ol className="space-y-7">
            {changes.map(({ versions, title, text }) => (
              <li key={versions}>
                <p className="text-body-sm font-mono text-muted">
                  Revisions {versions}
                </p>
                <h2 className="mt-1 font-semibold">{title}</h2>
                <p className="mt-1 leading-relaxed">{text}</p>
              </li>
            ))}
          </ol>
          <details className="mt-8 space-y-4 border-t border-line pt-4">
            <summary className="cursor-pointer py-2 font-semibold">
              Sources and limits
            </summary>
            <p>
              I reconstructed the{" "}
              <ExternalLink href="https://www.omegawatches.com/watch-omega-speedmaster-moonwatch-professional-co-axial-master-chronometer-chronograph-42-mm-31030425001004">
                Omega Speedmaster Professional
              </ExternalLink>{" "}
              from photographs and video. In the comparison images, 22 of 288
              reference points fall more than 20 pixels from their targets.
              Several points can belong to one part.
            </p>
            <p>
              The{" "}
              <ExternalLink href="https://ameblo.jp/t-watch-blog/entry-12959707282.html">
                service photographs
              </ExternalLink>
              ,{" "}
              <ExternalLink href="https://www.bilibili.com/video/BV1dUZ4B2EYr/?t=150">
                open barrel
              </ExternalLink>{" "}
              and{" "}
              <ExternalLink href="https://www.youtube.com/watch?v=gJDGvSYPijA&t=128s">
                3861 disassembly
              </ExternalLink>{" "}
              show how the parts fit together. I estimated hidden tooth counts,
              clearances and contact surfaces. The gaps in the exploded view
              separate parts for inspection.
            </p>
            <p>
              The{" "}
              <ExternalLink href="https://www.youtube.com/watch?v=UFBDXrpmQWQ&t=667s">
                dial
              </ExternalLink>{" "}
              and{" "}
              <ExternalLink href="https://www.youtube.com/watch?v=j0BzS9nggaw&t=246s">
                caseback
              </ExternalLink>{" "}
              recordings show two different watches. Neither shows the exact
              delay between the rear hammer and the hour hammer. The simulation
              uses a fixed beat rate and estimates how the movement divides the
              spring’s torque.
            </p>
            <p>
              <ExternalLink href="https://github.com/aclyx/alexleung.ca/tree/6abc2302a8ca171301c587897bcd54c065f451cb/scripts/moonwatch">
                Full revision log and measurements
              </ExternalLink>
            </p>
            <p>
              <a
                className="underline"
                href="/assets/moonwatch/movement.glb"
                download="movement.glb"
              >
                Download the 3D model for inspection (GLB, 40 MB)
              </a>
              . Open it in a 3D editor to inspect the parts. The code that
              drives the movement runs in the viewer.
            </p>
          </details>
        </div>
      </ResponsiveContainer>
    </PageShell>
  );
}
