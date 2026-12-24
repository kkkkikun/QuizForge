import DemoPage from './DemoPage';
import { Link, useSearchParams } from 'react-router-dom';
import { QUIZZES } from '../data';
import { BookOpen, ArrowRight, FileQuestion } from 'lucide-react';
import ThemeToggle from './ThemeToggle';

export default function HomePage() {
  const [params] = useSearchParams();
  if (params.has('demo')) return <DemoPage />;
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 font-sans flex flex-col justify-between">
      <nav className="bg-white border-b border-slate-200 py-4 px-6 sticky top-0 z-30 shadow-sm">
        <div className="max-w-4xl mx-auto flex items-center gap-3">
          <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center">
            <BookOpen className="w-5 h-5 text-white" />
          </div>
          <span className="font-bold text-base tracking-tight text-slate-950">QuizForge 题库</span>
          <div className="ml-auto flex items-center gap-3">
            <Link to="/?demo" className="text-sm font-semibold text-blue-600">English demo →</Link>
            <ThemeToggle />
          </div>
        </div>
      </nav>

      <main className="flex-grow px-4 md:px-6 py-10 max-w-4xl mx-auto w-full">
        <div className="mb-8">
          <h1 className="text-2xl md:text-3xl font-bold tracking-tight">选择题库</h1>
          <p className="text-slate-500 text-sm mt-1">
            共 {QUIZZES.length} 个题库，点击进入刷题。进度按题库分别保存在本机。
            <Link to="/convert" className="text-blue-600 font-semibold hover:underline ml-1">
              手上有资料？在线转成题库 →
            </Link>
          </p>
        </div>
        <div className="grid gap-4 md:grid-cols-2">
          {QUIZZES.map(q => (
            <Link
              to={`/quiz/${q.id}`}
              key={q.id}
              className="group bg-white rounded-2xl p-6 border border-slate-200 shadow-sm hover:border-blue-300 hover:shadow-md transition-all flex flex-col gap-3"
            >
              <div className="flex items-start justify-between">
                <div className="w-10 h-10 bg-blue-50 rounded-xl flex items-center justify-center">
                  <FileQuestion className="w-5 h-5 text-blue-600" />
                </div>
                <ArrowRight className="w-4 h-4 text-slate-300 group-hover:text-blue-600 group-hover:translate-x-1 transition-all" />
              </div>
              <h2 className="text-lg font-bold text-slate-900">{q.title}</h2>
              <p className="text-xs text-slate-500">
                共 {q.questionCount} 题 · 选择 {q.choice} · 填空 {q.blank}
                {q.essay > 0 && <> · 主观 {q.essay}</>}
                {q.programming > 0 && <> · 程序 {q.programming}</>}
              </p>
            </Link>
          ))}
        </div>
      </main>

      <footer className="bg-white border-t border-slate-200 py-6 px-6 text-center text-xs text-slate-400">
        <div className="max-w-4xl mx-auto space-y-1">
          <p>由 QuizForge 生成 · 规则 + LLM 解析</p>
          <p>
            <Link to="/about" className="hover:text-blue-600 transition-colors">关于 / 隐私说明</Link>
            {' · '}
            <a href="https://github.com/kkkkikun/QuizForge/issues/new?template=new-quiz.yml" target="_blank" rel="noreferrer" className="hover:text-blue-600 transition-colors">
              想要新题库？
            </a>
          </p>
        </div>
      </footer>
    </div>
  );
}
