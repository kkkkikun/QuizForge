import { useMemo } from 'react';
import type { AnswerMap, Question } from '../types';
import { gradeQuestion } from '../lib/grading';
import { renderQuestionStem } from '../lib/stem';
import { buildQuestionIssueUrl } from '../lib/issue';
import { ArrowLeft, CheckCircle2, XCircle, BookOpen, Flag, Star } from 'lucide-react';
import ChoiceQuestion from './question/ChoiceQuestion';
import MultipleQuestion from './question/MultipleQuestion';
import BlankQuestion from './question/BlankQuestion';
import GroupQuestion from './question/GroupQuestion';
import ProgrammingQuestion from './question/ProgrammingQuestion';
import EssayQuestion from './question/EssayQuestion';
import ContentBlocks from './question/ContentBlocks';

interface ScrollPracticeProps {
  questionsList: Question[];
  userAnswers: AnswerMap;
  quizId: string;
  quizTitle: string;
  onAnswer: (qId: number, answer: string | string[]) => void;
  onExit: () => void;
  onRedo?: (qId: number) => void;
}

const typeBadge = (t: string) =>
  t === 'choice' ? '单选题' : t === 'multiple' ? '多选题' : t === 'group' ? '组题' : t === 'essay' ? '主观题' : t === 'programming' ? '程序设计' : '核心填空题';

export default function ScrollPractice({
  questionsList, userAnswers, quizId, quizTitle, onAnswer, onExit, onRedo,
}: ScrollPracticeProps) {
  const stats = useMemo(() => {
    let answered = 0;
    let correct = 0;
    for (const q of questionsList) {
      const saved = userAnswers[q.id];
      if (saved === undefined) continue;
      answered++;
      if (gradeQuestion(q, saved)) correct++;
    }
    return { answered, total: questionsList.length, correct };
  }, [questionsList, userAnswers]);

  if (questionsList.length === 0) {
    return (
      <div className="max-w-3xl mx-auto space-y-6 py-2">
        <div className="bg-white rounded-2xl p-8 border border-slate-200 shadow-sm text-center space-y-4">
          <p className="text-sm text-slate-600">当前筛选下没有题目。</p>
          <button
            type="button"
            onClick={onExit}
            className="px-5 py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-semibold text-sm rounded-xl transition-all cursor-pointer"
          >
            返回主页
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto space-y-4 py-2">
      <div className="sticky top-[65px] z-20 bg-slate-50/95 backdrop-blur border border-slate-200 rounded-2xl px-4 py-3 shadow-sm flex items-center justify-between gap-3">
        <button
          type="button"
          onClick={onExit}
          className="inline-flex items-center gap-1.5 text-sm font-semibold text-slate-600 hover:text-slate-900 transition-colors px-2 min-h-11 rounded-lg hover:bg-slate-100"
        >
          <ArrowLeft size={16} /> 返回主页
        </button>
        <div className="text-right">
          <p className="text-xs font-bold text-slate-600 font-mono">已答 {stats.answered} / {stats.total}</p>
          <p className="text-[10px] font-semibold text-slate-400 font-mono">
            正确率 {stats.answered > 0 ? `${Math.round((stats.correct / stats.answered) * 100)}%` : '- -'}
          </p>
        </div>
      </div>

      {questionsList.map((q, idx) => {
        const savedAnswer = userAnswers[q.id];
        const isAnswered = savedAnswer !== undefined;
        const isCorrect = isAnswered && gradeQuestion(q, savedAnswer);
        return (
          <section
            key={q.id}
            id={`question-${q.id}`}
            className="bg-white rounded-2xl md:rounded-3xl p-5 md:p-7 border border-slate-200 shadow-sm space-y-5 scroll-mt-24"
          >
            <div className="flex items-center justify-between gap-3">
              <div className="flex items-center gap-2 flex-wrap">
                <span className="text-xs font-bold text-slate-500 bg-slate-100 px-2.5 py-1 rounded-md font-mono">第 {idx + 1} 题</span>
                <span className="text-xs font-bold text-blue-600 bg-blue-50 px-2.5 py-1 rounded-md">{typeBadge(q.type)}</span>
                {q.important && (
                  <span className="inline-flex items-center gap-1 text-xs font-bold text-amber-700 bg-amber-50 border border-amber-200 px-2.5 py-1 rounded-md">
                    <Star size={12} className="fill-amber-400 text-amber-500" /> 重点考题
                  </span>
                )}
              </div>
              {isAnswered && (
                <span className={`inline-flex items-center gap-1 text-xs font-bold px-2.5 py-1 rounded-md shrink-0 ${
                  isCorrect ? 'bg-emerald-50 text-emerald-700' : 'bg-rose-50 text-rose-700'
                }`}>
                  {q.type === 'programming' ? (
                    <><CheckCircle2 size={13} /> 已查看参考代码</>
                  ) : q.type === 'essay' ? (
                    <><CheckCircle2 size={13} /> 已查看参考答案</>
                  ) : isCorrect ? (
                    <><CheckCircle2 size={13} /> 答对了!</>
                  ) : (
                    <><XCircle size={13} /> 答错了!</>
                  )}
                </span>
              )}
            </div>

            {q.questionBlocks && q.questionBlocks.length > 0 ? (
              <ContentBlocks
                blocks={q.questionBlocks}
                imageAlt="题目配图"
                className="space-y-3 text-base md:text-lg font-bold text-slate-900 leading-relaxed font-sans"
              />
            ) : (
              <h2 className="text-base md:text-lg font-bold text-slate-900 leading-relaxed font-sans whitespace-pre-wrap">
                {renderQuestionStem(q.question, q.type, isAnswered)}
              </h2>
            )}

            {q.images && q.images.length > 0 && (
              <div className="space-y-3">
                {q.images.map((src, i) => (
                  <img
                    key={i}
                    src={src}
                    alt={`题目配图 ${i + 1}`}
                    loading="lazy"
                    className="block max-w-full max-h-80 rounded-xl border border-slate-200 bg-white mx-auto"
                  />
                ))}
              </div>
            )}

            {q.type === 'choice' ? (
              <ChoiceQuestion
                question={q}
                isAnswered={isAnswered}
                savedAnswer={savedAnswer}
                isCorrect={isCorrect}
                onAnswer={(v) => onAnswer(q.id, v)}
              />
            ) : q.type === 'multiple' ? (
              <MultipleQuestion
                question={q}
                isAnswered={isAnswered}
                savedAnswer={savedAnswer}
                onAnswer={(v) => onAnswer(q.id, v)}
              />
            ) : q.type === 'group' ? (
              <GroupQuestion
                question={q}
                isAnswered={isAnswered}
                savedAnswer={savedAnswer}
                onAnswer={(v) => onAnswer(q.id, v)}
                onRedo={onRedo ? () => onRedo(q.id) : undefined}
              />
            ) : q.type === 'essay' ? (
              <EssayQuestion
                question={q}
                isAnswered={isAnswered}
                onAnswer={(v) => onAnswer(q.id, v)}
              />
            ) : q.type === 'programming' ? (
              <ProgrammingQuestion
                question={q}
                isAnswered={isAnswered}
                onAnswer={(v) => onAnswer(q.id, v)}
              />
            ) : (
              <BlankQuestion
                question={q}
                isAnswered={isAnswered}
                savedAnswer={savedAnswer}
                onAnswer={(v) => onAnswer(q.id, v)}
              />
            )}

            {isAnswered && q.explanation && (
              <div className={`p-4 rounded-xl border flex gap-3 text-xs leading-relaxed ${
                isCorrect ? 'bg-emerald-50/40 border-emerald-100 text-emerald-900' : 'bg-rose-50/40 border-rose-100/60 text-rose-950'
              }`}>
                <div className="space-y-1.5">
                  <h4 className="font-bold flex items-center gap-1 text-slate-800 text-[12px] font-sans">
                    <BookOpen size={13} /> 考点详解与解说
                  </h4>
                  <p className="font-sans leading-relaxed text-[13px] text-slate-700">{q.explanation}</p>
                  <div className="flex flex-wrap gap-1.5 pt-1.5">
                    {q.tags.map(t => (
                      <span key={t} className="text-[10px] px-2 py-0.5 rounded-full font-semibold border bg-white text-slate-500 border-slate-200">
                        #{t}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            )}

            <a
              href={buildQuestionIssueUrl(quizId, quizTitle, q)}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1 text-xs text-slate-400 hover:text-rose-500 transition-colors self-start px-2 py-1.5 -mx-2"
            >
              <Flag size={12} /> 这道题有问题？报告给我们
            </a>
          </section>
        );
      })}
    </div>
  );
}
