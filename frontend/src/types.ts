export type QuestionType = 'choice' | 'multiple' | 'blank' | 'group' | 'programming' | 'essay';

// 练习筛选模式：全部 / 选择 / 填空 / 主观 / 程序 / 错题
export type FilterMode = 'all' | 'choice' | 'blank' | 'essay' | 'programming' | 'wrong';

// 答题记录：题目 id → 用户答案（单选为字母，多选/填空/组题为数组）
export type AnswerMap = { [qId: number]: string | string[] };

export interface SubQuestion {
  question: string;
  options: string[];
  answer: string;
  images?: string[];   // 子题配图（data URI）
}

export type ContentBlock =
  | { kind: 'text'; text: string }
  | { kind: 'table'; rows: string[][] }
  | { kind: 'image'; src: string };

export interface Question {
  id: number;
  type: QuestionType;
  question: string;         // The question stem, e.g. "数据库技术的核心是"
  options?: string[];       // Options for multiple choice (['A. 数据', 'B. 数据库管理系统', ...])
  answer: string | string[]; // Standard answer. For choice, e.g. 'B'. For blank, string array of correct blanks. For programming, reference code string.
  explanation?: string;     // Short explanation/remarks
  tags: string[];           // Topics, e.g. "数据库系统基础" or "SQL常用查询"
  subQuestions?: SubQuestion[];  // group 题型的子题
  images?: string[];        // 题目配图（data URI，生成时由 base64 转换）
  questionBlocks?: ContentBlock[];  // 题干块（含表格/图片，按顺序渲染）
  answerBlocks?: ContentBlock[];  // 主观题参考答案（文本 / 表格 / 图片，按顺序渲染）
  important?: boolean;      // 重点考题
}

export interface Quiz {
  id: string;
  title: string;
  questions: Question[];
}
