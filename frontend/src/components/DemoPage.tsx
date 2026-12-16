import { useState } from 'react';
import { Link } from 'react-router-dom';
import { BookOpen, ArrowRight, FileText, GitBranch, CheckCircle2, TriangleAlert } from 'lucide-react';
import { source, questions, runs } from '../demo.json';

const variants = ['Correct · D', 'Invalid · Z', 'Wrong · A'];
const explanations = [
  'A primary key uniquely identifies a row.',
  'A queue removes the oldest item first.',
  'HAVING filters groups after aggregation.',
  'A byte typically contains 8 bits.',
];

export default function DemoPage() {
  const [budget, setBudget] = useState(3);
  const [variant, setVariant] = useState(0);
  const [index, setIndex] = useState(3);
  const [choice, setChoice] = useState('');
  const run = runs[budget === 3 ? 3 + variant : budget];
  const question = questions[index];
  const correct = 'ABCD'[index];
  const invalid = run.status === 'Blocked';
  const mismatch = budget === 3 && variant === 2;
  const note = invalid ? 'Z is outside A–D. The validator blocks export.'
    : mismatch ? 'A is a valid option, but 2 bits is wrong. Structural checks miss this error.'
    : budget < 3 ? 'Missing answers trigger a warning. The parser can still export the quiz.'
    : 'All answers match the reference. Try a wrong response to see what slips through.';

  function selectQuestion(i: number) {
    setIndex(i);
    setChoice('');
  }

  return (
    <div lang="en" className="min-h-screen bg-slate-50 text-slate-900">
      <nav className="bg-white border-b border-slate-200">
        <div className="max-w-6xl mx-auto flex items-center gap-4 px-5 py-4 text-sm font-semibold">
          <Link to="/" className="inline-flex items-center gap-2 text-lg font-bold tracking-tight">
            <BookOpen className="text-blue-600" /> QuizForge
          </Link>
          <Link to="/" className="ml-auto text-slate-600">中文题库</Link>
          <a href="https://github.com/kkkkikun/QuizForge" className="text-blue-600">GitHub ↗</a>
        </div>
      </nav>
      <main className="max-w-6xl mx-auto px-5 py-9">
        <p className="text-xs font-bold uppercase tracking-widest text-blue-600">Interactive walkthrough</p>
        <h1 className="mt-2 text-3xl sm:text-4xl font-display font-bold tracking-tight">From study notes to a quiz</h1>
        <p className="mt-3 text-slate-600 max-w-2xl text-sm leading-relaxed">
          One answer is in the document. Three are missing. Adjust the call budget and inspect the results
          of recorded Python runs with simulated LLM replies. No API calls are made here.
        </p>
        <div className="grid lg:grid-cols-[1.2fr_1fr] gap-5 mt-7 items-start">
          <section className="border border-slate-200 rounded-2xl bg-white shadow-sm overflow-hidden">
            <div className="p-5 sm:p-6">
              <h2 className="flex gap-2 items-center font-bold text-lg"><GitBranch size={19}/> Parser settings</h2>
              <div className="flex flex-wrap items-center justify-between gap-3 mt-5">
                <span className="text-sm font-semibold">Model call limit</span>
                <div role="group" aria-label="Model call limit" className="flex rounded-xl p-1 bg-slate-100 gap-1">
                  {[0, 1, 2, 3].map(n => <button key={n} type="button" aria-pressed={budget === n}
                    onClick={() => setBudget(n)}
                    className="w-11 h-9 font-bold rounded-lg cursor-pointer text-sm aria-pressed:bg-blue-600 aria-pressed:text-[#fff] hover:ring-1 ring-blue-300">{n}</button>)}
                </div>
              </div>
              <label className="flex flex-wrap items-center justify-between gap-2 mt-3 text-sm font-semibold">
                Simulated reply for Q4
                <select value={variant} disabled={budget < 3}
                  onChange={e => { setVariant(Number(e.target.value)); selectQuestion(3); }}
                  className="rounded-lg border border-slate-200 px-3 h-11 bg-white min-w-48 disabled:opacity-50">
                  {variants.map((v, i) => <option value={i} key={v}>{v}</option>)}
                </select>
              </label>
              <p className="text-xs mt-2 text-slate-500">{budget < 3 ? 'Q4 needs a budget of 3.' : 'Change this reply to test the validator.'}</p>
            </div>
            <div className="px-5 sm:px-6 py-4 border-y border-slate-200 bg-slate-50">
              <div className="flex justify-between items-center text-xs text-slate-600 font-semibold mb-3">
                <span>Answer sources</span><span>{run.calls} / 3 simulated calls</span>
              </div>
              <div className="grid grid-cols-4 gap-2">
                {run.answers.map((a, i) => <button key={i} type="button" onClick={() => selectQuestion(i)}
                  aria-pressed={i === index} aria-label={'Inspect Q' + (i + 1)}
                  className="rounded-xl cursor-pointer bg-white border border-slate-200 aria-pressed:ring-2 ring-blue-500 py-3 hover:border-blue-500">
                  <span className="block text-xs text-slate-500">Q{i + 1}</span>
                  <b className="block text-2xl my-1">{a || '–'}</b>
                  <span className={'text-xs font-semibold ' + (questions[i].key ? 'text-emerald-700' : a ? 'text-blue-600' : 'text-slate-500')}>
                    {questions[i].key ? 'Source' : a ? 'Model' : 'Missing'}
                  </span>
                </button>)}
              </div>
            </div>
            <div className="p-5 sm:px-6 text-sm" role="status">
              <h3 className="font-bold flex items-center gap-2">
                {invalid || mismatch || budget < 3 ? <TriangleAlert size={18} className="text-amber-500"/> : <CheckCircle2 size={18} className="text-emerald-700"/>}
                Structural validation · {run.status}
              </h3>
              <p className="mt-2 text-slate-600 leading-relaxed">{note}</p>
            </div>
          </section>
          <section className="bg-white border border-slate-200 rounded-2xl shadow-sm p-5 sm:p-6">
            <div className="flex items-center justify-between text-sm">
              <h2 className="font-bold text-lg">Try a question</h2>
              <span className="text-slate-500">Question {index + 1} of 4</span>
            </div>
            <p className="mt-2 text-xs text-slate-500">Graded against a human answer key.</p>
            <h3 className="my-5 font-semibold text-lg">{question.stem}</h3>
            <div className="grid gap-2">
              {Object.entries(question.options).map(([letter, text]) =>
                <button type="button" key={letter} aria-pressed={choice === letter} onClick={() => setChoice(letter)}
                  className="flex items-center gap-3 rounded-xl border border-slate-200 py-2 px-3 text-sm cursor-pointer hover:border-blue-500 aria-pressed:border-blue-600 aria-pressed:bg-blue-50">
                  <b className="rounded-lg bg-slate-100 w-8 h-8 grid place-items-center">{letter}</b>{text}
                </button>)}
            </div>
            <p role="status" className="mt-4 text-sm font-medium">
              {choice && ((choice === correct ? 'Correct. ' : 'The answer is ' + correct + '. ') + explanations[index])}
            </p>
            <button type="button" className="w-full mt-3 py-3 flex items-center justify-center gap-2 rounded-xl bg-blue-600 hover:bg-blue-700 text-[#fff] font-semibold text-sm cursor-pointer"
              onClick={() => selectQuestion((index + 1) % questions.length)}>Next question <ArrowRight size={16}/></button>
          </section>
        </div>
        <div className="mt-5 flex flex-wrap items-start justify-between gap-4 text-sm">
          <details className="min-w-0 flex-1 basis-60">
            <summary className="font-semibold cursor-pointer py-2"><FileText size={16} className="inline mx-1"/> View source document</summary>
            <pre className="text-xs leading-6 whitespace-pre-wrap bg-white border border-slate-200 p-4 rounded-xl">{source}</pre>
          </details>
          <Link to="/convert?lang=en" className="font-semibold text-blue-600 py-2">Convert your own document →</Link>
        </div>
      </main>
    </div>
  );
}
