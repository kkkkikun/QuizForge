import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { getQuiz } from '../data';
import type { AnswerMap, FilterMode, Question, Quiz } from '../types';
import { collectWrongQuestions } from '../lib/grading';
import Dashboard from './Dashboard';
import PracticeSession from './PracticeSession';
import ScrollPractice from './ScrollPractice';
import ExamSession from './ExamSession';
import ExamResult from './ExamResult';
import ExamSetupView from './ExamSetupView';
import { pickExamQuestions } from '../lib/exam';
import { BookOpen, Loader2 } from 'lucide-react';

// 进入题库时从 localStorage 恢复答题记录（惰性初始化；切题库靠 key 重挂载重新执行）
function loadAnswers(storageKey: string): AnswerMap {
  if (!storageKey) return {};
  try {
    const cached = localStorage.getItem(storageKey);
    return cached ? JSON.parse(cached) : {};
  } catch {
    return {};
  }
}

export default function QuizPage() {
  const { id } = useParams<{ id: string }>();

  // 答题记录（题库就绪时从 localStorage 恢复，见下方加载 effect）
  const [userAnswers, setUserAnswers] = useState<AnswerMap>({});

  // 题库数据按需加载（data/<id>.json 独立 chunk）
  const [quiz, setQuiz] = useState<Quiz | undefined | null>(null);  // null=加载中, undefined=不存在
  useEffect(() => {
    let alive = true;
    getQuiz(id ?? '').then(q => {
      if (!alive) return;
      setQuiz(q);
      // 题库就绪时一并恢复本地答题记录并设置标题（放进异步回调，避免 effect 内同步 setState）
      if (q) {
        document.title = q.title;
        setUserAnswers(loadAnswers(`quizforge-answers-${q.id}`));
      }
    });
    return () => { alive = false; };
  }, [id]);

  const [activeState, setActiveState] = useState<'dashboard' | 'session' | 'scroll' | 'examSetup' | 'exam' | 'examResult'>('dashboard');
  const [examQuestions, setExamQuestions] = useState<Question[]>([]);
  const [examDuration, setExamDuration] = useState(20);
  const [examAnswers, setExamAnswers] = useState<AnswerMap>({});
  const [examUsedSec, setExamUsedSec] = useState(0);
  const [filterMode, setFilterMode] = useState<FilterMode>('all');
  const [currentIndex, setCurrentIndex] = useState(0);
  // 练习列表在进入答题时快照：刷题中作答变化不会改变本次列表（错题卷重做答对后尤其重要）
  const [questionsList, setQuestionsList] = useState<Question[]>([]);

  const QUESTIONS: Question[] = quiz?.questions ?? [];
  const storageKey = quiz ? `quizforge-answers-${quiz.id}` : '';

  const computeList = (mode: FilterMode): Question[] => {
    if (mode === 'choice') return QUESTIONS.filter(q => q.type === 'choice' || q.type === 'multiple' || q.type === 'group');
    if (mode === 'blank') return QUESTIONS.filter(q => q.type === 'blank');
    if (mode === 'essay') return QUESTIONS.filter(q => q.type === 'essay');
    if (mode === 'programming') return QUESTIONS.filter(q => q.type === 'programming');
    if (mode === 'wrong') return collectWrongQuestions(QUESTIONS, userAnswers);
    return QUESTIONS;
  };
  const examPool = QUESTIONS.filter(q => q.type !== 'programming' && q.type !== 'essay');

  if (quiz === null) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center font-sans">
        <div className="flex items-center gap-2 text-slate-400 text-sm">
          <Loader2 size={16} className="animate-spin" /> 题库加载中…
        </div>
      </div>
    );
  }

  if (!quiz) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center font-sans">
        <div className="text-center space-y-4">
          <p className="text-slate-600">题库不存在：{id}</p>
          <Link to="/" className="text-blue-600 font-semibold hover:underline">← 返回首页</Link>
        </div>
      </div>
    );
  }

  const handleAnswer = (qId: number, v: string | string[]) => {
    const updated = { ...userAnswers, [qId]: v };
    setUserAnswers(updated);
    try { localStorage.setItem(storageKey, JSON.stringify(updated)); } catch { /* ignore */ }
  };
  const handleClearAnswers = () => {
    setUserAnswers({});
    try { localStorage.removeItem(storageKey); } catch { /* ignore */ }
  };
  const handleClearOne = (qId: number) => {
    const updated = { ...userAnswers };
    delete updated[qId];
    setUserAnswers(updated);
    try { localStorage.setItem(storageKey, JSON.stringify(updated)); } catch { /* ignore */ }
  };
  const handleStartExam = (count: number, durationMin: number) => {
    setExamQuestions(pickExamQuestions(examPool, count));
    setExamDuration(durationMin);
    setExamAnswers({});
    setActiveState('exam');
  };
  const handleExamSubmit = (answers: AnswerMap, usedSec: number) => {
    setExamAnswers(answers);
    setExamUsedSec(usedSec);
    setActiveState('examResult');
  };
  const handleStartPractice = (qId: number) => {
    const list = computeList(filterMode);
    const idx = list.findIndex(q => q.id === qId);
    setQuestionsList(list);
    setCurrentIndex(idx !== -1 ? idx : 0);
    setActiveState('session');
  };
  const handleStartScroll = () => {
    setQuestionsList(computeList(filterMode));
    setActiveState('scroll');
  };

  const handleExport = () => {
    const payload = {
      app: 'QuizForge',
      version: 1,
      quizId: quiz.id,
      title: quiz.title,
      exportedAt: new Date().toISOString(),
      answers: userAnswers,
    };
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `quizforge-progress-${quiz.id}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handleImport = async (file: File) => {
    try {
      const payload = JSON.parse(await file.text());
      if (payload.app !== 'QuizForge' || payload.quizId !== quiz.id) {
        alert('进度文件与当前题库不匹配，请确认导出来源。');
        return;
      }
      const imported: AnswerMap = payload.answers || {};
      setUserAnswers(imported);
      try { localStorage.setItem(storageKey, JSON.stringify(imported)); } catch { /* ignore */ }
      alert(`已导入 ${Object.keys(imported).length} 条答题记录。`);
    } catch {
      alert('进度文件解析失败，请确认是 QuizForge 导出的 JSON。');
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 font-sans flex flex-col justify-between">
      <nav className="bg-white border-b border-slate-200 py-4 px-6 sticky top-0 z-30 shadow-sm">
        <div className="max-w-4xl mx-auto flex items-center justify-between">
          <Link to="/" className="flex items-center gap-3 hover:opacity-90 transition-opacity">
            <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
              <BookOpen className="w-5 h-5 text-white" />
            </div>
            <div>
              <span className="font-bold text-base tracking-tight text-slate-950 block leading-tight">{quiz.title}</span>
              <span className="text-[10px] text-slate-500 font-bold uppercase tracking-wider block leading-none pt-0.5">QuizForge</span>
            </div>
          </Link>
          <Link to="/" className="text-xs font-semibold text-slate-500 hover:text-blue-600 transition-colors">← 全部题库</Link>
        </div>
      </nav>

      <main className="flex-grow px-4 md:px-6 py-6 max-w-4xl mx-auto w-full">
        {activeState === 'dashboard' ? (
          <Dashboard
            questions={QUESTIONS}
            userAnswers={userAnswers}
            onStartPractice={handleStartPractice}
            onStartScroll={handleStartScroll}
            onStartExam={() => setActiveState('examSetup')}
            onClearAnswers={handleClearAnswers}
            onExport={handleExport}
            onImport={handleImport}
            filterMode={filterMode}
            onFilterChange={setFilterMode}
          />
        ) : activeState === 'session' ? (
          <PracticeSession
            questionsList={questionsList}
            initialIndex={currentIndex}
            userAnswers={userAnswers}
            quizId={quiz.id}
            quizTitle={quiz.title}
            onAnswer={handleAnswer}
            onExit={() => setActiveState('dashboard')}
            onRedo={handleClearOne}
          />
        ) : activeState === 'scroll' ? (
          <ScrollPractice
            questionsList={questionsList}
            userAnswers={userAnswers}
            quizId={quiz.id}
            quizTitle={quiz.title}
            onAnswer={handleAnswer}
            onExit={() => setActiveState('dashboard')}
            onRedo={handleClearOne}
          />
        ) : activeState === 'examSetup' ? (
          <ExamSetupView
            total={examPool.length}
            onStart={handleStartExam}
            onExit={() => setActiveState('dashboard')}
          />
        ) : activeState === 'exam' ? (
          <ExamSession
            questions={examQuestions}
            durationMin={examDuration}
            onSubmit={handleExamSubmit}
            onExit={() => setActiveState('dashboard')}
          />
        ) : (
          <ExamResult
            questions={examQuestions}
            answers={examAnswers}
            usedSec={examUsedSec}
            onRetry={() => setActiveState('examSetup')}
            onExit={() => setActiveState('dashboard')}
          />
        )}
      </main>

      <footer className="bg-white border-t border-slate-200 py-6 px-6 text-center text-xs text-slate-400">
        <div className="max-w-4xl mx-auto"><p>© 2026 {quiz.title} · 由 QuizForge 生成</p></div>
      </footer>
    </div>
  );
}
