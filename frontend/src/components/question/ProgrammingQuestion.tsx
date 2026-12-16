import { useState } from 'react';
import { Check, Code2 } from 'lucide-react';
import type { Question } from '../../types';

interface ProgrammingQuestionProps {
  question: Question;
  isAnswered: boolean;
  onAnswer: (v: string) => void;
}

// 程序设计题：自评模式，点击查看参考代码后记为已完成
export default function ProgrammingQuestion({ question, isAnswered, onAnswer }: ProgrammingQuestionProps) {
  const [revealed, setRevealed] = useState(isAnswered);
  const refCode = typeof question.answer === 'string' ? question.answer : '';
  const show = isAnswered || revealed;

  return (
    <div className="space-y-3 pt-2">
      {!show ? (
        <button
          type="button"
          onClick={() => { setRevealed(true); onAnswer('viewed'); }}
          className="w-full min-h-11 px-5 bg-blue-600 hover:bg-blue-700 text-white font-semibold text-sm rounded-xl transition-all cursor-pointer inline-flex items-center justify-center gap-2"
        >
          <Code2 size={16} /> 查看参考代码
        </button>
      ) : (
        <div className="space-y-2">
          <p className="text-xs font-bold text-emerald-700 flex items-center gap-1">
            <Check size={14} /> 参考代码
          </p>
          <pre className="bg-slate-950 text-slate-100 rounded-xl p-4 overflow-x-auto text-xs leading-relaxed">
            <code>{refCode || '暂无参考代码'}</code>
          </pre>
        </div>
      )}
    </div>
  );
}
