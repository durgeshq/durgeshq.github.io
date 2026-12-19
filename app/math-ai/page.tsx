import { mathAi, upcomingProgrammes } from "../content";
import { SelectedBlogPosts } from "../components/blog-posts";
import { sectionMetadata } from "../site-metadata";

export const metadata = sectionMetadata(
  "Math–AI",
  "Durgesh Kumar on AI safety, human agency, and mathematical research in contextuality and the inverse Galois problem.",
);

function InlineText({ parts }: { parts: { text: string; href?: string }[] }) {
  return parts.map((part) =>
    part.href ? <a key={part.href} href={part.href}>{part.text}</a> : part.text,
  );
}

export default function MathAiPage() {
  const [affine, iliad] = upcomingProgrammes;

  return (
    <article className="math-ai-page">
      <header className="page-heading">
        <h1>Math–AI</h1>
      </header>
      <p>
        {mathAi.introduction} In January 2027, I’ll attend the{" "}
        <a className="programme-link" href={affine.url}>{affine.title}</a>, followed by the{" "}
        <a className="programme-link" href={iliad.url}>{iliad.title}</a> in February.{" "}
        <InlineText parts={mathAi.blog} />
      </p>
      <p>{mathAi.perspective}</p>
      <p><InlineText parts={mathAi.projects} /></p>
      <SelectedBlogPosts />
    </article>
  );
}
