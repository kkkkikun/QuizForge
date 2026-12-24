import { useState } from 'react';
import { Check, Eye } from 'lucide-react';
import type { Question } from '../../types';
import ContentBlocks from './ContentBlocks';

interface EssayQuestionProps {
  question: Question;
  isAnswered: boolean;
  onAnswer: (v: string) => void;
}

// 主观题：自评模式，点击查看参考答案后记为已完成
export default function EssayQuestion({ question, isAnswered, onAnswer }: EssayQuestionProps) {
  const [revealed, setRevealed] = useState(isAnswered);
  const show = isAnswered || revealed;
  const blocks = question.answerBlocks && question.answerBlocks.length > 0
    ? question.answerBlocks
    : [{
        kind: 'text' as const,
        text: Array.isArray(question.answer) ? question.answer.join('\n') : question.answer,
      }];

  return (
    <div className="space-y-3 pt-2">
      {!show ? (
        <button
          type="button"
          onClick={() => { setRevealed(true); onAnswer('viewed'); }}
          className="w-full min-h-11 px-5 bg-blue-600 hover:bg-blue-700 text-white font-semibold text-sm rounded-xl transition-all cursor-pointer inline-flex items-center justify-center gap-2"
        >
          <Eye size={16} /> 查看参考答案
        </button>
      ) : (
        <div className="space-y-3">
          <p className="text-xs font-bold text-emerald-700 flex items-center gap-1">
            <Check size={14} /> 参考答案
          </p>
          <div className="bg-slate-50 rounded-xl border border-slate-200 p-4 text-sm text-slate-800 leading-relaxed">
            <ContentBlocks blocks={blocks} imageAlt="参考答案配图" />
          </div>
        </div>
      )}
    </div>
  );
}
