import katex from 'katex';

interface Props {
  expression: string;
}

export function KatexMath({ expression }: Props) {
  const tex = expression
    .replace(/\*\*/g, '^')
    .replace(/\*/g, ' \\cdot ');
  const html = katex.renderToString(tex, { throwOnError: false, displayMode: false });
  return <span className="font-serif text-base" dangerouslySetInnerHTML={{ __html: html }} />;
}
