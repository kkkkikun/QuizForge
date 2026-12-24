import type { ContentBlock } from '../../types';

interface ContentBlocksProps {
  blocks: ContentBlock[];
  imageAlt?: string;
  className?: string;
  textClassName?: string;
}

// 题干 / 参考答案富内容块（文本、表格、图片按顺序渲染）
export default function ContentBlocks({
  blocks,
  imageAlt = '配图',
  className = 'space-y-3',
  textClassName = 'whitespace-pre-wrap',
}: ContentBlocksProps) {
  return (
    <div className={className}>
      {blocks.map((b, i) => {
        if (b.kind === 'table') {
          const [head, ...body] = b.rows;
          return (
            <div key={i} className="overflow-x-auto">
              <table className="min-w-full border-collapse text-xs">
                {head && (
                  <thead>
                    <tr>
                      {head.map((cell, c) => (
                        <th key={c} className="border border-slate-300 bg-slate-100 px-2.5 py-1.5 text-left font-bold text-slate-700">
                          {cell}
                        </th>
                      ))}
                    </tr>
                  </thead>
                )}
                <tbody>
                  {body.map((row, r) => (
                    <tr key={r}>
                      {row.map((cell, c) => (
                        <td key={c} className="border border-slate-300 bg-white px-2.5 py-1.5 align-top whitespace-pre-wrap font-normal text-slate-800">
                          {cell}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          );
        }
        if (b.kind === 'image') {
          return (
            <img
              key={i}
              src={b.src}
              alt={imageAlt}
              loading="lazy"
              className="block max-w-full max-h-96 rounded-xl border border-slate-200 bg-white mx-auto"
            />
          );
        }
        return <p key={i} className={textClassName}>{b.text}</p>;
      })}
    </div>
  );
}
