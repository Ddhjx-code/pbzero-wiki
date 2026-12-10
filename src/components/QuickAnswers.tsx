import { PageQA } from "@/lib/content";

/**
 * Answer-shaped summary rendered above the long-form sections.
 *
 * Written for extraction rather than for browsing: each entry is a real
 * question followed by a self-contained 40-60 word answer, so a model or a
 * featured snippet can lift one block without needing the surrounding page.
 * It also feeds the page's FAQPage JSON-LD, so the visible copy and the
 * structured data can never drift apart.
 */
export default function QuickAnswers({ qa }: { qa?: PageQA[] }) {
  if (!qa || qa.length === 0) {
    return null;
  }

  return (
    <section className="mb-8 rounded-xl border border-border bg-card p-5 sm:p-6">
      <h2 className="text-sm font-semibold uppercase tracking-wide text-muted-foreground mb-4">
        Quick answers
      </h2>
      <dl className="space-y-4">
        {qa.map((item) => (
          <div key={item.q}>
            <dt className="font-semibold text-foreground mb-1">{item.q}</dt>
            <dd className="text-sm text-muted-foreground leading-relaxed m-0">
              {item.a}
            </dd>
          </div>
        ))}
      </dl>
    </section>
  );
}
