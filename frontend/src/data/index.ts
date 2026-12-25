import type { Quiz } from '../types';

// 由 quizforge --react-frontend 生成：清单（轻量）+ 各题库独立 JSON 按需加载
export interface QuizMeta {
  id: string;
  title: string;
  questionCount: number;
  choice: number;
  blank: number;
  programming: number;
  essay: number;
}

export const QUIZZES: QuizMeta[] = [
  {
    "id": "db",
    "title": "数据库原理题库",
    "questionCount": 48,
    "choice": 48,
    "blank": 0,
    "programming": 0,
    "essay": 0
  },
  {
    "id": "net",
    "title": "2026年重点复习题库",
    "questionCount": 68,
    "choice": 49,
    "blank": 19,
    "programming": 0,
    "essay": 0
  },
  {
    "id": "cet4",
    "title": "大英四级速记（CET-4）",
    "questionCount": 32,
    "choice": 28,
    "blank": 4,
    "programming": 0,
    "essay": 0
  },
  {
    "id": "thermal",
    "title": "热物理在工程技术中的应用",
    "questionCount": 9,
    "choice": 8,
    "blank": 1,
    "programming": 0,
    "essay": 0
  },
  {
    "id": "python",
    "title": "Python程序基础期末复习",
    "questionCount": 46,
    "choice": 30,
    "blank": 6,
    "programming": 10,
    "essay": 0
  },
  {
    "id": "maogai-01",
    "title": "毛概·导论测试题",
    "questionCount": 58,
    "choice": 58,
    "blank": 0,
    "programming": 0,
    "essay": 0
  },
  {
    "id": "maogai-02",
    "title": "毛概·第一章测试题",
    "questionCount": 55,
    "choice": 55,
    "blank": 0,
    "programming": 0,
    "essay": 0
  },
  {
    "id": "maogai-03",
    "title": "毛概·第二章习题",
    "questionCount": 57,
    "choice": 57,
    "blank": 0,
    "programming": 0,
    "essay": 0
  },
  {
    "id": "maogai-04",
    "title": "毛概·第三章测试题",
    "questionCount": 59,
    "choice": 59,
    "blank": 0,
    "programming": 0,
    "essay": 0
  },
  {
    "id": "maogai-05",
    "title": "毛概·第四章测试题",
    "questionCount": 54,
    "choice": 54,
    "blank": 0,
    "programming": 0,
    "essay": 0
  },
  {
    "id": "maogai-06",
    "title": "毛概·第五章测试题",
    "questionCount": 62,
    "choice": 62,
    "blank": 0,
    "programming": 0,
    "essay": 0
  },
  {
    "id": "maogai-07",
    "title": "毛概·第六章",
    "questionCount": 74,
    "choice": 74,
    "blank": 0,
    "programming": 0,
    "essay": 0
  },
  {
    "id": "maogai-08",
    "title": "毛概·第七章测试题",
    "questionCount": 63,
    "choice": 63,
    "blank": 0,
    "programming": 0,
    "essay": 0
  },
  {
    "id": "maogai-09",
    "title": "毛概·第八章测试题",
    "questionCount": 63,
    "choice": 63,
    "blank": 0,
    "programming": 0,
    "essay": 0
  },
  {
    "id": "software",
    "title": "软件工程习题一",
    "questionCount": 20,
    "choice": 20,
    "blank": 0,
    "programming": 0,
    "essay": 0
  },
  {
    "id": "software-2",
    "title": "软件工程综合大题",
    "questionCount": 11,
    "choice": 0,
    "blank": 0,
    "programming": 0,
    "essay": 11
  },
  {
    "id": "compiler",
    "title": "编译原理综合复习",
    "questionCount": 212,
    "choice": 114,
    "blank": 48,
    "programming": 0,
    "essay": 50
  }
];

const modules = import.meta.glob<{ default: Quiz }>('./*.json');
const cache: Record<string, Quiz> = {};

export async function getQuiz(id: string): Promise<Quiz | undefined> {
  if (cache[id]) return cache[id];
  const load = modules[`./${id}.json`];
  if (!load) return undefined;
  cache[id] = (await load()).default;
  return cache[id];
}
